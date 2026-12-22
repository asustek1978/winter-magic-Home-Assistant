/* Winter Magic v1.0.0 • ASUSTEK78 • no external scripts or assets. */
(() => {
  "use strict";
  const KEY = "__winterMagic_1";
  if (window[KEY]) return;
  window[KEY] = true;
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const mobile = matchMedia("(max-width: 760px), (pointer: coarse) and (max-width: 1366px)");
  const palette = [0, 49, 122, 195, 260, 318];
  const clamp = (x, lo, hi, fallback) => Number.isFinite(x) ? Math.min(hi, Math.max(lo, x)) : fallback;
  const hue = (x) => ((x % 360) + 360) % 360;
  const color = (h, s, l, a=1) => "hsla(" + hue(h) + "," + s + "%," + l + "%," + a + ")";
  const rand = (seed) => {const v = Math.sin(seed * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v);};
  const TAU = Math.PI * 2;

  class WinterRenderer {
    constructor() {
      this.config = {};
      this.canvas = null;
      this.frame = 0;
      this.phase = 0;
      this.last = 0;
      this.bulbs = [];
      this.flakes = [];
      this.resize = this.resize.bind(this);
      this.tick = this.tick.bind(this);
      this.reconcile = this.reconcile.bind(this);
      for (const q of [mobile, motion]) q.addEventListener("change", this.reconcile);
      window.addEventListener("resize", this.resize, {passive:true});
      document.addEventListener("visibilitychange", this.reconcile);
      window.addEventListener("pageshow", this.reconcile);
      window.addEventListener("pagehide", () => this.stop());
    }

    setConfig(data) {
      this.config = {
        active: data.active === true && data.enabled === true,
        garland: data.garland === true,
        snow: data.snow === true,
        fir: data.fir === true,
        mobile: data.mobile === true,
        desktop: data.desktop === true,
        brightness: clamp(data.brightness, 0, 100, 70) / 100,
        speed: clamp(data.speed, 1, 100, 35) / 100,
        size: clamp(data.size, 50, 150, 100) / 100,
        spacing: clamp(data.spacing, 60, 160, 100) / 100,
        effect: ["rainbow","wave","twinkle","breathing","classic","warm","static"].includes(data.effect) ? data.effect : "rainbow"
      };
      this.reconcile();
    }

    isVisible() {
      const c = this.config;
      return c.active && !document.hidden &&
        (mobile.matches ? c.mobile : c.desktop) &&
        ((c.garland && c.brightness > 0) || c.fir || (c.snow && !motion.matches));
    }

    animated() {
      return !motion.matches && ((this.config.snow) ||
        (this.config.garland && this.config.brightness > 0 &&
          !["static","warm"].includes(this.config.effect)));
    }

    reconcile() {
      if (!this.isVisible()) { this.stop(); return; }
      if (!this.canvas) {
        this.canvas = document.createElement("canvas");
        this.canvas.id = "winter-magic-overlay";
        this.canvas.setAttribute("aria-hidden", "true");
        this.canvas.setAttribute("role", "presentation");
        Object.assign(this.canvas.style, {
          position:"fixed", inset:"0", width:"100%", height:"100%",
          zIndex:"2147483000", pointerEvents:"none", userSelect:"none",
          display:"block", margin:"0", padding:"0", border:"0"
        });
        document.body.appendChild(this.canvas);
        this.ctx = this.canvas.getContext("2d", {alpha:true});
        if (!this.ctx) { this.stop(); return; }
      }
      this.resize();
    }

    stop() {
      if (this.frame) cancelAnimationFrame(this.frame);
      this.frame = 0;
      this.last = 0;
      if (this.canvas) this.canvas.remove();
      this.canvas = null;
      this.ctx = null;
      this.base = null;
      this.bulbs = [];
      this.flakes = [];
    }

    resize() {
      if (!this.canvas || !this.isVisible()) return;
      const c = this.config;
      if (this.frame) cancelAnimationFrame(this.frame);
      this.frame = 0;
      this.last = 0;
      this.w = this.canvas.clientWidth || innerWidth;
      this.h = this.canvas.clientHeight || innerHeight;
      if (!this.w || !this.h) return;
      // Maximum backing-store size keeps tablets and high-DPI screens economical.
      this.dpr = Math.min(devicePixelRatio || 1, 2, Math.sqrt(5000000 / (this.w*this.h)));
      this.canvas.width = Math.max(1, Math.round(this.w*this.dpr));
      this.canvas.height = Math.max(1, Math.round(this.h*this.dpr));
      this.ctx.setTransform(this.dpr,0,0,this.dpr,0,0);
      this.base = document.createElement("canvas");
      this.base.width = this.canvas.width;
      this.base.height = this.canvas.height;
      const b = this.base.getContext("2d");
      b.setTransform(this.dpr,0,0,this.dpr,0,0);
      this.bulbs = [];
      if (c.fir) this.drawFir(b);
      if (c.garland && c.brightness > 0) this.drawWire(b);
      const n = Math.min(62, Math.max(14, Math.floor(this.w*this.h/27000)));
      this.flakes = c.snow ? Array.from({length:n}, (_,i) => ({
        x:rand(i+11)*this.w, y:rand(i+74)*this.h, r:1+rand(i+93)*2.1,
        speed:13+rand(i+169)*25, sway:7+rand(i+182)*12, seed:rand(i+264)*TAU
      })) : [];
      this.draw(0);
      if (this.animated()) this.frame = requestAnimationFrame(this.tick);
    }

    drawFir(b) {
      // Original procedural branches, kept to the very corners.
      const reach = mobile.matches ? 38 : 82;
      const extent = mobile.matches ? 12 : 23;
      const corners = [[0,0,1,1],[this.w,0,-1,1],[0,this.h,1,-1],[this.w,this.h,-1,-1]];
      for (const [x,y,sx,sy] of corners) {
        b.save();
        b.translate(x,y);
        b.scale(sx,sy);
        b.lineCap = "round";
        for (let side=0;side<2;side++) {
          b.save();
          if (side) b.transform(0,1,1,0,0,0);
          for (let j=0;j<3;j++) {
            const len=reach*(1-j*.22);
            const offset=2+j*4;
            const yAt = t => offset + t*extent*(0.6+j*.11);
            b.strokeStyle="rgba(57,48,32,.88)";
            b.lineWidth=1.5;
            b.beginPath(); b.moveTo(0,offset); b.lineTo(len,yAt(1)); b.stroke();
            for(let k=2;k<Math.floor(len/2.5);k++) {
              const t=k*2.5/len, px=t*len, py=yAt(t);
              for (let s of [-1,1]) {
                const r=rand(k+47*j+139*side+(s+1)*23);
                const needle=(extent*.35+4)*(.46+r*.43)*(1-.4*t);
                b.strokeStyle=k%3===0 ? "rgba(45,115,74,.86)" :
                  k%3===1 ? "rgba(16,71,45,.92)" : "rgba(70,143,86,.88)";
                b.lineWidth=.85+(mobile.matches?0:.45);
                b.beginPath(); b.moveTo(px,py);
                b.lineTo(px+needle*.85,py+s*needle); b.stroke();
                if (r>.79 && s===-1) {
                  b.fillStyle="rgba(236,249,255,.70)";
                  b.beginPath(); b.ellipse(px+needle*.45,py-needle*.5,2.1,.9,.3,0,TAU); b.fill();
                }
              }
            }
          }
          b.restore();
        }
        b.restore();
      }
    }

    drawWire(b) {
      const m = mobile.matches;
      const inset=m ? 3.5 : 6;
      const amp=m ? 2 : 3.6;
      const radius=(m?3.2:4.7)*this.config.size;
      const spacing=(m?25:38)*this.config.spacing;
      const w=this.w,h=this.h;
      // Traverse clockwise; lamps point inward, never reserve layout space.
      const sides=[
        [inset,inset,w-2*inset,1,0,0,1],
        [w-inset,inset,h-2*inset,0,1,-1,0],
        [w-inset,h-inset,w-2*inset,-1,0,0,-1],
        [inset,h-inset,h-2*inset,0,-1,1,0]
      ];
      let idx=0;
      b.lineCap="round";
      for (const [x,y,len,dx,dy,nx,ny] of sides) {
        if (len<=0) continue;
        const count=Math.max(1,Math.round(len/spacing));
        const getPoint = t => {
          const s=amp*Math.sin(Math.PI*t)*Math.sin(t*count*Math.PI/2);
          return [x+dx*len*t+nx*s,y+dy*len*t+ny*s];
        };
        b.beginPath();
        for(let i=0;i<=Math.max(4,count*5);i++){
          const [px,py]=getPoint(i/Math.max(4,count*5));
          i ? b.lineTo(px,py) : b.moveTo(px,py);
        }
        b.lineWidth=m?1.2:1.75;
        b.strokeStyle="rgba(10,31,23,.88)";
        b.stroke();
        b.lineWidth=.6;
        b.strokeStyle="rgba(55,105,73,.72)";
        b.stroke();
        for(let j=0;j<count;j++){
          const [px,py]=getPoint((j+.5)/count);
          const angle=Math.atan2(ny,nx)-Math.PI/2;
          const cx=px+nx*radius*1.35, cy=py+ny*radius*1.35;
          this.bulbs.push({x:cx,y:cy,angle,r:radius,i:idx++});
          b.save(); b.translate(px,py); b.rotate(angle);
          b.fillStyle="rgba(28,66,42,.96)";
          b.fillRect(-radius*.49,-.5,radius*.98,radius*.85);
          b.fillStyle="rgba(85,125,78,.75)";
          b.fillRect(-radius*.43,0,radius*.86,Math.max(.7,radius*.21));
          b.restore();
        }
      }
    }

    bulbStyle(i) {
      const {effect} = this.config;
      const p=this.phase;
      const base=palette[i%palette.length];
      switch(effect) {
        case "rainbow": return [i*19+p*68, .85+.15*Math.sin(i*.18+p)];
        case "wave": return [i*13+p*35,.33+.67*(.5+.5*Math.sin(i*.37-p*3))**2];
        case "twinkle": return [base,.45+.55*(.5+.5*Math.sin(p*2.3+rand(i+36)*TAU))**2];
        case "breathing": return [i*21+p*12,.37+.63*(.5+.5*Math.sin(p*1.7))];
        case "classic": return [base,.75+.25*Math.sin(i*.9+p*2)];
        case "warm": return [44,.92];
        case "static": return [i*19,.93];
        default: return [base,.9];
      }
    }

    draw(dt) {
      const ctx=this.ctx;
      if (!ctx || !this.base) return;
      const c=this.config;
      ctx.clearRect(0,0,this.w,this.h);
      ctx.drawImage(this.base,0,0,this.w,this.h);
      if (c.snow && !motion.matches) {
        ctx.fillStyle="rgba(240,249,255,.77)";
        for (const f of this.flakes) {
          f.y+=f.speed*dt;
          f.x+=Math.sin(this.phase*.7+f.seed)*f.sway*dt;
          if(f.y>this.h+4) {f.y=-4; f.x=(f.x+this.w*.41)%this.w;}
          if(f.x<-4) f.x=this.w+4;
          if(f.x>this.w+4) f.x=-4;
          ctx.beginPath(); ctx.arc(f.x,f.y,f.r,0,TAU); ctx.fill();
        }
      }
      for(const b of this.bulbs){
        const [h,intensity]=this.bulbStyle(b.i);
        const lum=c.brightness*intensity;
        const r=b.r;
        ctx.save(); ctx.translate(b.x,b.y); ctx.rotate(b.angle);
        const glow=ctx.createRadialGradient(0,0,r*.3,0,0,r*3.2);
        glow.addColorStop(0,color(h,100,63,lum*.52));
        glow.addColorStop(.38,color(h,100,54,lum*.25));
        glow.addColorStop(1,color(h,100,48,0));
        ctx.fillStyle=glow;
        ctx.fillRect(-r*3.2,-r*3.2,r*6.4,r*6.4);
        const glass=ctx.createLinearGradient(-r,-r,r,r);
        glass.addColorStop(0,color(h,100,72,lum));
        glass.addColorStop(.45,color(h,98,57,lum));
        glass.addColorStop(1,color(h,85,39,lum));
        ctx.fillStyle=glass;
        ctx.beginPath(); ctx.ellipse(0,0,r*.8,r*1.22,0,0,TAU); ctx.fill();
        ctx.strokeStyle=color(h,100,78,lum*.68);
        ctx.lineWidth=.65; ctx.stroke();
        ctx.fillStyle="rgba(255,255,255,"+(lum*.8)+")";
        ctx.beginPath(); ctx.ellipse(-r*.25,-r*.36,r*.22,r*.48,-.17,0,TAU); ctx.fill();
        ctx.restore();
      }
    }

    tick(ts) {
      this.frame=0;
      if(!this.isVisible() || !this.canvas) { this.stop(); return; }
      if (!this.animated()) return;
      if(!this.last) this.last=ts;
      const elapsed=ts-this.last;
      if(elapsed>=32){
        const dt=Math.min(.09,elapsed/1000);
        this.last=ts;
        this.phase+=dt*(.20+this.config.speed*1.8);
        this.draw(dt);
      }
      this.frame=requestAnimationFrame(this.tick);
    }
  }

  const renderer = new WinterRenderer();
  let connection = null, unsubscribe = null, retry = 0, generation = 0;
  let listening = false;
  function waitForHass() {
    clearTimeout(retry);
    if (!document.body) {retry=setTimeout(waitForHass,500);return;}
    const current=document.querySelector("home-assistant")?.hass?.connection;
    if (!current) {retry=setTimeout(waitForHass,1000);return;}
    if (current===connection && listening) return;
    if (unsubscribe) {Promise.resolve(unsubscribe()).catch(()=>{}); unsubscribe=null;}
    if (connection?.removeEventListener) connection.removeEventListener("disconnected", onDisconnected);
    connection=current;
    listening=true;
    const g=++generation;
    connection.addEventListener?.("disconnected",onDisconnected);
    Promise.resolve(connection.subscribeMessage(data=>{
      if(g===generation) renderer.setConfig(data || {});
    },{type:"winter_magic/subscribe"})).then(unsub=>{
      if(g!==generation) {Promise.resolve(unsub()).catch(()=>{});return;}
      unsubscribe=unsub;
    }).catch(()=>{
      if(g!==generation)return;
      renderer.setConfig({});
      listening=false;
      retry=setTimeout(waitForHass,5000);
    });
  }
  // HA's connection automatically renews subscriptions after reconnect.
  function onDisconnected() {renderer.setConfig({});}
  waitForHass();
})();
