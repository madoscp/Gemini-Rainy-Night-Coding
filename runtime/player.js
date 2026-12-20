/* One clock for Canvas and all optional local extensions. Time is in active playback seconds. */
(() => {
  'use strict';
  const S=window.GeminiScene, opts={master:true,rate:30};
  for(const key of S.keys)opts[key]=true;
  let view=null, pausedByHost=false, hostLimit=Infinity;
  let timer=0, raf=0, previous=-1, deadline=0, time=0, ticks=0, pending=true;
  const limit=()=>Math.min(opts.rate,hostLimit);
  const frozen=()=>pausedByHost||document.hidden;
  function cancel() {
    if(raf)cancelAnimationFrame(raf);
    if(timer)clearTimeout(timer);
    raf=timer=0; previous=-1;deadline=0;
  }
  function vsync(){timer=0;raf=requestAnimationFrame(step);}
  function schedule(now) {
    if(!view||!view.active||frozen()||raf||timer)return;
    const wait=deadline-now;
    if(wait>21)timer=setTimeout(vsync,Math.floor(wait-12));
    else vsync();
  }
  function step(stamp) {
    raf=0;
    if(!view||frozen()||!view.active)return;
    // Vsync timestamps are stable even when the callback itself is a few ms late.
    const now=stamp;
    if(now+.75>=deadline){
      const interval=1000/limit();
      const gap=previous<0?0:now-previous;
      // Avoid catching up the time spent asleep if an OS suspends the renderer.
      if(gap>0 && gap<Math.max(1300,interval*2.4))time+=gap/1000;
      previous=now;
      deadline=deadline>0 && now-deadline<interval ? deadline+interval : now+interval;
      view.paint(time);ticks++;
    }
    schedule(performance.now());
  }
  function sync(reconfigure){
    if(reconfigure)pending=true;
    cancel();
    if(!view)return;
    if(pending){
      const flags={};
      for(const k of S.keys)flags[k]=opts.master&&opts[k];
      view.set(flags,opts.master);view.paint(time,true);pending=false;
    }
    if(view.active&&!frozen()){
      previous=performance.now();
      deadline=previous+1000/limit();
      schedule(previous);
    }
  }
  window.wallpaperPropertyListener={
    applyUserProperties(p){
      if(!p)return;
      let reset=false,rate=false;
      for(const k of Object.keys(opts)){
        if(!p[k] || !Object.prototype.hasOwnProperty.call(p[k],'value'))continue;
        const v=p[k].value;
        if(k==='rate'){
          if([15,30,60].includes(Number(v)) && Number(v)!==opts.rate){opts.rate=Number(v);rate=true;}
        }else{
          const on=v===true||v===1||v==='true'||v==='1';
          if(on!==opts[k]){opts[k]=on;reset=true;}
        }
      }
      if(reset||rate)sync(reset);
    },
    applyGeneralProperties(p){
      if(p && 'fps' in p){
        const n=Number(p.fps),fps=Number.isFinite(n)&&n>0?n:Infinity;
        if(fps!==hostLimit){hostLimit=fps;sync(false);}
      }
    },
    setPaused(pause){
      if(pausedByHost!==!!pause){pausedByHost=!!pause;sync(false);}
    }
  };
  document.addEventListener('visibilitychange',()=>sync(false));
  window.addEventListener('pagehide',cancel);
  window.addEventListener('pageshow',()=>{if(view&&!timer&&!raf)sync(false);});
  const ready=S.create(document.getElementById('pixel'),Math.floor(Math.random()*2147483647)).then(renderer=>{
    view=renderer;sync(true);
    document.documentElement.dataset.ready='yes';
    return true;
  });
  // Local controller only. The Wallpaper Engine build has no on-screen controls.
  window.GeminiPlayer=Object.freeze({
    ready,
    status:()=>({time,ticks,painted:view?view.paints:0,submitted:view?view.submittedPixels:0,
      fps:limit(),paused:frozen(),scheduled:!!(raf||timer),enabled:!!(view&&view.active)}),
    addLocalPass(fn){if(typeof fn!=='function')throw new TypeError('Expected pixel pass');return ready.then(()=>{view.addPass(fn);sync(true);});}
  });
})();
