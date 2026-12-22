/* Offscreen canvas smoke tests, no browser/HA server needed.
 * Run: node tests/test_renderer.cjs (requires @napi-rs/canvas). */
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const vm=require("node:vm");
const {createCanvas}=require("@napi-rs/canvas");
const source=fs.readFileSync(path.join(__dirname,"../custom_components/winter_magic/frontend/winter-magic.js"),"utf8");
const config={active:true,enabled:true,garland:true,snow:false,fir:true,
 desktop:true,mobile:true,brightness:70,speed:35,size:100,spacing:100,effect:"rainbow"};
function run(w,h,mobile,reduced=false,previewName) {
  let overlay=null, subscriber, disconnected, frameId=0, callbacks=new Map();
  const body={appendChild(el){overlay=el;}};
  const media=(matches)=>({matches,addEventListener(){}});
  const connection={
    subscribeMessage(fn,msg){assert.equal(msg.type,"winter_magic/subscribe");subscriber=fn;return Promise.resolve(()=>{});},
    addEventListener(name,fn){if(name==="disconnected")disconnected=fn;},removeEventListener(){}
  };
  const ctx={
    window:null,innerWidth:w,innerHeight:h,devicePixelRatio:1,
    document:{body,hidden:false,querySelector:()=>({hass:{connection}}),
      addEventListener(){},
      createElement(tag){
        assert.equal(tag,"canvas");
        const canv=createCanvas(w,h);
        Object.defineProperties(canv,{clientWidth:{value:w}, clientHeight:{value:h}});
        canv.style={};canv.setAttribute=()=>{};canv.remove=()=>{if(overlay===canv)overlay=null;};
        return canv;
      }},
    addEventListener(){},matchMedia:q=>media(q.includes("reduced-motion")?reduced:mobile),
    requestAnimationFrame(fn){const id=++frameId;callbacks.set(id,fn);return id;},
    cancelAnimationFrame(id){callbacks.delete(id);},setTimeout,clearTimeout,console
  };
  ctx.window=ctx;
  vm.createContext(ctx);vm.runInContext(source,ctx);
  subscriber(config);
  assert(overlay);
  assert.equal(overlay.style.pointerEvents,"none");
  assert.equal(overlay.width,w);assert.equal(overlay.height,h);
  const a=overlay.toBuffer("image/png");
  for(let t=10;t<1000;t+=34){const batch=[...callbacks];callbacks.clear();for(const [,fun]of batch)fun(t);}
  const b=overlay.toBuffer("image/png");
  assert.equal(a.equals(b),reduced);
  if(previewName){
    const preview=createCanvas(w,h),p=preview.getContext("2d");
    p.fillStyle="#13222e";p.fillRect(0,0,w,h);
    p.fillStyle="#e1efff";p.font=(mobile?"bold 20px":"bold 28px")+" sans-serif";
    p.fillText("Winter Magic",mobile?22:40,65);
    const cols=mobile?2:4;const gap=12,pad=mobile?22:40,tile=(w-2*pad-gap*(cols-1))/cols;
    for(let i=0;i<8;i++){const x=pad+(i%cols)*(tile+gap), y=99+Math.floor(i/cols)*104;
      p.fillStyle="#203649";p.beginPath();p.roundRect(x,y,tile,90,10);p.fill();
      p.fillStyle="#a5c1d5"; p.font="14px sans-serif";p.fillText(["Освещение","Температура","Влажность","Шторы","Музыка","Климат","Датчики","Камеры"][i],x+10,y+23);
      p.fillStyle="#e4f3ff";p.font="bold 20px sans-serif";p.fillText(["Вкл","22,3 °C","59 %","80 %","Пауза","Авто","OK","4"][i],x+10,y+58);}
    p.drawImage(overlay,0,0);
    fs.writeFileSync(path.join(__dirname,"../..",previewName),preview.toBuffer("image/png"));
  }
  for(const effect of ["rainbow","wave","twinkle","breathing","classic","warm","static"]){
    subscriber({...config,effect});assert(overlay);
    assert.equal(callbacks.size, reduced||["warm","static"].includes(effect)?0:1);
  }
  subscriber({...config,enabled:false});assert.equal(overlay,null);assert.equal(callbacks.size,0);
  subscriber({...config,mobile:!mobile,desktop:mobile});assert.equal(overlay,null);
  subscriber({...config,active:false});assert.equal(overlay,null);
  subscriber({...config,garland:false,fir:false,snow:false});assert.equal(overlay,null);
  subscriber({...config,garland:false,fir:false,snow:true});assert.equal(!!overlay,!reduced);
  subscriber(config);assert(overlay);disconnected();assert.equal(overlay,null);
  subscriber(config);assert(overlay);subscriber({...config,active:false});assert.equal(overlay,null);
}
run(1280,800,false,false,"desktop-preview.png");
run(390,844,true,false,"mobile-preview.png");
run(800,600,false,true);
console.log("PASS: real canvas rendering; desktop/mobile, all seven effects, filtering, disable, disconnect/reconnect, snow and reduced-motion.");
