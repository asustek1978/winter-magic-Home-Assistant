"""Chromium smoke tests with a mocked authenticated HA WebSocket connection.

Requires Python Playwright and Chromium. Run from repository root.
This is not a substitute for testing on a running Home Assistant installation.
"""
import json
from pathlib import Path
import time
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).parents[1]
SCRIPT=ROOT/"custom_components/winter_magic/frontend/winter-magic.js"
BASE={"active":True,"enabled":True,"garland":True,"fir":True,"snow":False,
      "desktop":True,"mobile":True,"brightness":70,"speed":35,"size":100,
      "spacing":100,"effect":"rainbow"}
HTML="""<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{margin:0;background:#111b26;color:#dfeafa;font:17px sans-serif}
main{padding:42px 25px;max-width:920px;margin:auto} h1{font-size:28px}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:14px}
article{padding:22px;border-radius:12px;background:#1a2c3b;border:1px solid #304658}
button{color:white;background:#217b94;border:0;border-radius:8px;padding:12px}
small{display:block;color:#a6bac9;margin-top:8px}
</style><home-assistant></home-assistant><main><h1>Зимнее оформление</h1>
<p>Пример независимого интерфейса для проверки рамки.</p><section>
<article>Освещение<small>Комната</small></article><article>22,3 °C<small>Температура</small></article>
<article>59 %<small>Влажность</small></article><article>Дома<small>Состояние</small></article>
<article>Музыка<small>Колонка</small></article><article>Шторы<small>Управление</small></article>
</section><p><button id="real">Проверить управление</button></p></main>
<script>window.clicked=0;document.querySelector('#real').onclick=()=>window.clicked++;
let eventCallback; const listeners={};
document.querySelector('home-assistant').hass={connection:{
 subscribeMessage(cb, msg){if(msg.type!=='winter_magic/subscribe') throw Error('bad type'); eventCallback=cb; return Promise.resolve(()=>{});},
 addEventListener(name,fn){listeners[name]=fn;},removeEventListener(name){delete listeners[name];}
}};
window.sendMagic=(config)=>eventCallback(config);window.disconnectMagic=()=>listeners.disconnected();
</script>"""

def run(browser, viewport, mobile=False):
    context=browser.new_context(viewport=viewport,is_mobile=mobile,has_touch=mobile,device_scale_factor=1)
    page=context.new_page()
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.set_content(HTML)
    page.add_script_tag(path=str(SCRIPT))
    page.evaluate("(c)=>window.sendMagic(c)",BASE)
    overlay=page.locator("#winter-magic-overlay")
    assert overlay.count()==1
    assert overlay.evaluate("(e)=>getComputedStyle(e).pointerEvents")=="none"
    assert overlay.evaluate("(e)=>[e.clientWidth,e.clientHeight]")==[viewport["width"],viewport["height"]]
    page.wait_for_timeout(120)
    first=overlay.evaluate("(e)=>e.toDataURL()")
    page.wait_for_timeout(600)
    second=overlay.evaluate("(e)=>e.toDataURL()")
    assert first!=second, "rainbow must animate"
    page.locator("#real").click()
    assert page.evaluate("window.clicked")==1,"overlay must let clicks pass"
    page.screenshot(path=str(ROOT.parent/("mobile-preview.png" if mobile else "desktop-preview.png")))
    for effect in ["wave","twinkle","breathing","classic","warm","static","rainbow"]:
        page.evaluate("(c)=>window.sendMagic(c)",{**BASE,"effect":effect})
        assert overlay.count()==1
        page.wait_for_timeout(80)
    page.evaluate("(c)=>window.sendMagic(c)",{**BASE,"effect":"static"})
    initial=overlay.evaluate("(e)=>e.toDataURL()")
    page.wait_for_timeout(500)
    assert initial==overlay.evaluate("(e)=>e.toDataURL()"),"static mode must not animate"
    page.evaluate("(c)=>window.sendMagic(c)",{**BASE,"mobile":not mobile,"desktop":mobile})
    assert overlay.count()==0
    page.evaluate("(c)=>window.sendMagic(c)",{**BASE,"enabled":False})
    assert overlay.count()==0
    page.evaluate("(c)=>window.sendMagic(c)",BASE)
    assert overlay.count()==1
    page.evaluate("window.disconnectMagic()")
    assert overlay.count()==0
    page.evaluate("(c)=>window.sendMagic(c)",BASE)
    assert overlay.count()==1
    page.evaluate("(c)=>window.sendMagic(c)",{**BASE,"active":False})
    assert overlay.count()==0
    assert not errors,errors
    context.close()

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path="/usr/bin/chromium",headless=True,args=["--no-sandbox"])
    run(browser,{"width":1280,"height":800})
    run(browser,{"width":390,"height":844},True)
    # Accessibility: animation is paused for reduced motion.
    page=browser.new_page(viewport={"width":800,"height":600},reduced_motion="reduce")
    page.set_content(HTML)
    page.add_script_tag(path=str(SCRIPT))
    page.evaluate("(c)=>window.sendMagic(c)",BASE)
    el=page.locator("#winter-magic-overlay")
    before=el.evaluate("(e)=>e.toDataURL()")
    page.wait_for_timeout(500)
    assert before==el.evaluate("(e)=>e.toDataURL()")
    browser.close()
    print("PASS: desktop/mobile render, animation modes, click-through, master, device filters, disconnect, season, reduced motion.")
