/* Rainy Harbor | offline canvas painter. All coordinates are on the approved 960x540 grid. */
(() => {
  'use strict';
  const W=960,H=540,N=W*H;
  const keys=['hands','terminal','whale','rain','drops','water','city','blink','prism','breathing','steam','lamp'];
  const tau=2*Math.PI, clamp=x=>x<=0?0:x>=1?1:x;
  const rgb=(r,g,b)=>((255<<24)|((b|0)<<16)|((g|0)<<8)|(r|0))>>>0;
  const mix=(a,b,t)=>rgb((a&255)+((b&255)-(a&255))*t,((a>>>8)&255)+(((b>>>8)&255)-((a>>>8)&255))*t,(a>>>16&255)+((b>>>16&255)-(a>>>16&255))*t);
  const noise=(n)=>{
    n=Math.imul(n^(n>>>16),0x7feb352d);n=Math.imul(n^(n>>>15),0x846ca68b);
    return ((n^(n>>>16))>>>0)/4294967296;
  };
  async function create(canvas,seed){
    const art=window.HarborArt;
    const img=new Image();img.src=art.image;await img.decode();
    const tmp=document.createElement('canvas');tmp.width=W;tmp.height=img.height;
    const tx=tmp.getContext('2d',{alpha:false,willReadFrequently:true});
    tx.drawImage(img,0,0);
    const atlas=new Uint32Array(tx.getImageData(0,0,W,img.height).data.buffer);
    tmp.width=tmp.height=1;
    const base=atlas.subarray(0,N),ctx=canvas.getContext('2d',{alpha:false});
    ctx.imageSmoothingEnabled=false;
    const screen=ctx.createImageData(W,H),dst=new Uint32Array(screen.data.buffer);
    const fx={},cache=Object.create(null),passes=[];
    let reset=true,active=true,allowPasses=true,paints=0,submitted=0,L,T,R,B;
    function dirty(l,t,r,b){L=Math.min(l,L);R=Math.max(r,R);T=Math.min(t,T);B=Math.max(b,B)}
    function tick(key,id){
      if(!reset&&cache[key]===id)return false;
      cache[key]=id;return true;
    }
    function set(flags,master=true){
      allowPasses=!!master;
      active=allowPasses&&passes.length>0;
      for(const k of keys){fx[k]=allowPasses&&!!flags[k];if(fx[k])active=true}
      reset=true;
    }
    set(Object.fromEntries(keys.map(k=>[k,true])));
    const rng=s=>()=>noise((s+=0x9e3779b9)|0);
    // Compile sparse cel blits so the bounding boxes can overlap without erasing
    // another effect. Each write belongs only to its original silhouette union.
    const cells={};
    for(const [name,[x,y,w,h,count,pos]] of Object.entries(art.cels)){
      const idx=[],offset=[];
      for(let j=0;j<w*h;j++){
        for(let k=1;k<count;k++)if(atlas[pos+j]!==atlas[pos+k*w*h+j]){
          idx.push((y+Math.floor(j/w))*W+x+j%w);offset.push(j);break;
        }
      }
      let data=new Uint32Array(count*idx.length);
      for(let k=0;k<count;k++)for(let j=0;j<idx.length;j++)data[k*idx.length+j]=atlas[pos+k*w*h+offset[j]];
      cells[name]={x,y,w,h,idx:Int32Array.from(idx),data};
    }
    function emit(name,pose){
      if(!tick(name,pose))return;
      const c=cells[name],n=c.idx.length;
      for(let i=0;i<n;i++)dst[c.idx[i]]=c.data[pose*n+i];
      dirty(c.x,c.y,c.x+c.w,c.y+c.h);
    }
    const score=RainKeys.create(art,rng(seed+71),rgb,base,dst);
    const sky=new Uint8Array(N);
    for(let j=0;j<art.glass.length;j+=2)sky.fill(1,art.glass[j],art.glass[j+1]);
    const rand=rng(seed+1713);
    const streaks=[],beads=[];
    for(let i=0;i<431;i++){
      const far=i<286;
      const len=far?4+Math.floor(6*rand()):8+Math.floor(10*rand());
      const alphas=new Float32Array(len);
      const power=(far?.127:.247)*(.55+rand()*.85);
      for(let z=0;z<len;z++)alphas[z]=power*(.09+.91*Math.sin(Math.PI*(z+1)/(len+1))**.65);
      streaks.push({base:Math.floor(rand()*W),cycle:rand(),rate:(far?67+rand()*48:127+rand()*72)/405,
        wind:rand()*4+1,slope:rand()<.52?1:0,len,alphas});
    }
    function bead(x,y,home){
      beads.push({x,y,home,phase:rand(),speed:1/(4.7+rand()*7.8),dist:30+rand()*103,
        width:rand()<.52,sign:rand()<.5?-1:1,trail:13+Math.floor(rand()*16)});
    }
    for(let b of art.beads)bead(b[0],b[1],b[2]);
    for(let j=0;j<62;j++){
      let x,y;
      do{x=2+Math.floor(rand()*956);y=1+Math.floor(301*rand())}while(!sky[y*W+x]);
      bead(x,y,null);
    }
    const ice=rgb(176,221,255),white=rgb(230,246,255),navy=rgb(19,41,112);
    const touched=new Int32Array(N),hit=new Uint8Array(N);
    let amount=0;
    function mark(i){
      if(!hit[i]){hit[i]=1;touched[amount++]=i}
    }
    function wet(i,c,a){
      if(!sky[i]||a<.006)return;
      mark(i);dst[i]=mix(dst[i],c,a);
    }
    // Tolerate sub-ms rounding of the rAF clock exactly at a frame boundary.
    const sample=(t,hz)=>Math.floor((t+.00075)*hz);
    function glass(frame,rate){
      const t=frame/rate;
      // Previous streaks only, never resample the still or displace solid objects.
      for(let j=0;j<amount;j++){let i=touched[j];hit[i]=0;dst[i]=base[i]}
      amount=0;
      if(fx.water){
        // Convert integer ticks directly: (61 / 14) * 14 can round below 61.
        const q=Math.floor(frame*14/rate)/14;
        for(let j=0;j<art.water.length;j++){
          const i=art.water[j],x=i%W,y=(i/W)|0;
          const f=Math.sin(y*1.23+x*.15-q*1.77)+.55*Math.sin(q*2.25+x*.35+y*.58);
          wet(i,f>0?white:navy,Math.abs(f)*.135);
        }
      }
      if(fx.city){
        for(let k=0;k<art.city.length;k++){
          const a=art.city[k],f=Math.sin((.14+noise(k+seed)*.33)*t+tau*noise(k*37+seed+17));
          const alpha=.045*(1+f)+.42*clamp((f-.89)/.11)*Number(k%4===0);
          for(let n=0;n<a.length;n++)wet(a[n],navy,alpha);
        }
      }
      if(fx.rain){
        for(let j=0;j<streaks.length;j++){
          const s=streaks[j],a=t*s.rate+s.cycle,u=a-Math.floor(a),y=Math.floor(u*405)-15;
          const x=(s.base+Math.floor(a)*97+Math.floor(u*s.wind))%W;
          if(y<0||y-s.len>371)continue;
          for(let k=0;k<s.len;k++){
            let xx=x-(s.slope&&k>9?1:0);
            if(xx>=0)wet((y-k)*W+xx,ice,s.alphas[k]);
          }
        }
      }
      if(fx.drops)for(let j=0;j<beads.length;j++){
        const d=beads[j],a=t*d.speed+d.phase,u=a-Math.floor(a);
        if(d.home)for(let k=0;k<d.home.length;k+=2){
          const i=d.home[k];mark(i);dst[i]=base[d.home[k+1]];
        }
        const h=clamp((u-.16)/.79),v=clamp((h-.34)/.26);
        const dist=Math.floor(d.dist*(.12*h+.22*v*v*(3-2*v)+.66*h*h*h));
        const side=d.sign*(dist>55?2:dist>17?1:0);
        const p=(d.y+dist)*W+d.x+side,al=clamp(u*8)*clamp((1-u)*8)*(d.home?.94:.68);
        if(!sky[p])continue;
        let trail=Math.min(d.trail,dist+4);
        for(let z=2;z<trail;z++){
          const px=p-W*z-side+d.sign*(dist-z>55?2:dist-z>17?1:0);
          if(!sky[px])break;
          wet(px,ice,al*(.32-.29*z/trail));
        }
        wet(p-W,ice,al*.5);wet(p+W,white,al*.95);wet(p,navy,al*.52);
        wet(p+1,ice,al*.71);wet(p-1,white,al*.55);wet(p-1-W,white,al*.71);
        if(d.width){wet(p+W*2,ice,al*.52);wet(p+W+1,white,al*.75);wet(p+1-W,ice,al*.43)}
      }
      dirty(0,0,W,374);
    }
    const heat=rgb(255,192,90);
    function lamp(q){
      const t=q/8,amt=.033+.022*Math.sin(t*1.45)+.017*Math.sin(t*.83+3.1);
      for(let j=0;j<art.lamp.length;j++){
        const i=art.lamp[j];
        dst[i]=mix(base[i],heat,amt*(i>W*350?1.6:1));
      }
      dirty(0,149,390,540);
    }
    const steamBase=base.slice(390*W,461*W);
    for(let j=0;j<art.clear.length;j+=2)steamBase[art.clear[j]-390*W]=base[art.clear[j+1]];
    const vapor=rgb(251,216,231);
    function plume(q){
      let t=q/18;
      for(let y=390;y<461;y++){
        let i=y*W+192;
        for(let j=i;j<i+55;j++)dst[j]=steamBase[j-390*W];
      }
      for(let k=0;k<2;k++)for(let y=0;y<65;y++){
        const f=y/65,g=t*(1.56+k*.19)-y*.117+k*2.6;
        const mid=Math.round(218+(.7+f*11)*Math.sin(g)+3.1*f*Math.sin(t*.91-y*.18+k*1.6));
        const amp=(.79+.20*Math.cos(g*.75-y*.055))*Math.pow(1-f,.75)*(k?.4:.91);
        let w=Math.round(1+f*4+1.5*(1-Math.sin(g)));
        let i=(460-y)*W+mid;
        for(let a=-w;a<=w;a++){
          const n=i+a;
          dst[n]=mix(dst[n],vapor,amp*(1-.76*Math.abs(a)/(w+1)));
        }
      }
      dirty(192,390,247,461);
    }
    const rainbow=[rgb(173,251,255),rgb(255,206,250),rgb(255,241,187),white];
    function facet(k){
      for(let j=0;j<art.prism.length;j++){
        let p=art.prism[j],x=p%W,y=(p/W)|0;
        const f=1-Math.abs((x-650)+.49*(y-120)-k*3)/10;
        dst[p]=f>0?mix(base[p],rainbow[(k>>2)&3],.54*f):base[p];
      }
      dirty(653,119,740,284);
    }
    function eyelid(t){
      const n=Math.floor(t/5.74);
      let a=t-5.74*n-(n===0?2.88:.6+noise(seed+17*n)*4.13);
      if(a>.358&&noise(seed+n*183)>.79)a-=.395;
      if(a<0||a>=.31)return 0;
      return a<.026?1:a<.049?2:a<.07?3:a<.094?4:a<.168?5:a<.197?4:a<.234?3:a<.273?2:1;
    }
    function paint(t,force=false){
      reset=reset||force;
      L=W;T=H;R=B=0;
      if(reset){dst.set(base);dirty(0,0,W,H);amount=0;hit.fill(0)}
      if(fx.rain||fx.drops||fx.city||fx.water){
        const rate=fx.rain?30:fx.drops?24:fx.water?14:5,q=sample(t,rate);
        if(tick('weather',q))glass(q,rate);
      }
      if(fx.steam&&tick('steam',sample(t,18)))plume(cache.steam);
      if(fx.lamp&&tick('lamp',sample(t,8)))lamp(cache.lamp);
      if(fx.blink)emit('blink',eyelid(t));
      if(fx.whale)emit('whale',1+Math.floor((t*.304+.017*Math.sin(t*1.88))%1*32));
      if(fx.breathing)emit('breathing',Math.round(4.5-4.5*Math.cos(t*2.24+.17*Math.sin(t*2.26)+.24*Math.sin(t*.47))));
      if(fx.prism){
        const n=Math.floor(t/9.3),a=t-9.3*n-(n===0?1.17:1+noise(seed+229*n)*4);
        let k=a<0||a>2.8?-10:Math.floor(a*22);
        if(tick('prism',k))facet(k);
      }
      score.paint(t,fx,emit,dirty,reset);
      if(allowPasses)for(let k=0;k<passes.length;k++)passes[k](t,dst,base,dirty,reset);
      if(R>L&&B>T){ctx.putImageData(screen,0,0,L,T,R-L,B-T);paints++;submitted+=(R-L)*(B-T)}
      reset=false;
    }
    return {paint,set,addPass(fn){passes.push(fn);active=allowPasses;reset=true},
      get active(){return active},get paints(){return paints},get submittedPixels(){return submitted},
      score};
  }
  window.GeminiScene=Object.freeze({create,keys});
})();
