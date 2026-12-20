/* Rainy Harbor — an event score shared by finger poses and editor.
   All state is a function of active time, independent of render cadence. */
(() => {
  'use strict';
  const W=960, EW=104, EH=136, rows=16, pitch=8;
  function create(art, random, rgb, base, dst) {
    const palette=[0,rgb(237,121,207),rgb(99,213,249),rgb(178,124,245),rgb(253,176,130),rgb(99,167,238),rgb(131,131,228)];
    const source=[],hands=[[],[]],events=[];
    // Paragraph templates: indentation, token colours, and variable token lengths.
    const patterns=[
      [0,'12324'],[1,'223'],[1,'13242'],[2,'2234'],[2,'142'],[1,'31'],[1,'22324'],[0,'2'],
      [0,'132'],[1,'1224'],[1,'232'],[2,'2132'],[3,'242'],[2,'324'],[1,'12'],[0,'3']
    ];
    const choose=n=>Math.floor(random()*n);
    let t=0,prev=choose(2),last=[-2,-2],digits=[1,0],burst=0,speed=.14;
    function add(line,len,enter){
      let side=random()<.72 ? 1-prev : prev;
      if(t-last[side]<.224)side=1-side;
      t=Math.max(t,last[side]+.226);
      let d=enter?2:choose(3);
      if(d===digits[side]&&random()<.73)d=(d+1+choose(2))%3;
      digits[side]=d;
      const stroke={t,line,len,enter,d,pace:.88+random()*.2,depth:random()>.34?4:3};
      events.push(stroke);hands[side].push(stroke);prev=side;last[side]=t;
      if(!--burst||burst<0){burst=5+choose(12);speed=.103+random()*.045}
      t+=speed*(.74+random()*.53);
      if(burst===1&&random()<.45)t+=.11+random()*.21;
    }
    for(let i=0;i<192;i++){
      const tpl=patterns[i%16];
      const pixels=new Uint8Array(EW*8),stops=[4+tpl[0]*7];
      let x=stops[0],guide=tpl[0];
      for(let a=0;a<guide;a++)for(let y=0;y<8;y++)pixels[y*EW+2+a*7]=6;
      for(let j=0;j<tpl[1].length;j++){
        const color=+tpl[1][j];
        let len=3+choose(j===0?5:6);
        if(tpl[1].length>=5)len=Math.min(len,6);
        for(let n=0;n<len && x<97-(tpl[1].length-j-1)*9;n++){
          let size=random()<.34?2:3;
          for(let k=0;k<size;k++)for(let y=2;y<6;y++)pixels[y*EW+x+k]=color;
          x+=size;stops.push(x);
        }
        x+=3+choose(2)
      }
      source.push({pixels,stops});
      add(i,0,true);
      t+=random()*.12;
      for(let j=1;j<stops.length;j++)add(i,j,false);
      t+=.12+random()*.26;
      if(i%4===3||random()<.11)t+=.74+random()*1.86;
    }
    const length=t+1.12;
    const find=(a,u)=>{
      let l=0,r=a.length;
      while(l<r){const m=(l+r)>>>1;if(a[m].t<=u)l=m+1;else r=m}
      return l-1;
    };
    // Leave the editor score (including its RNG stream) completely intact.
    // Allocate anticipation and release inside the available gap on this hand.
    // The pad travels down a short arc. A long pause permits a higher pickup.
    for(let side=0;side<hands.length;side++){
      const a=hands[side];
      for(let j=0;j<a.length;j++){
        const e=a[j], prev=a[j-1]||a[a.length-1], next=a[j+1]||a[0];
        const from=e.t-prev.t+(j===0?length:0), to=next.t-e.t+(j+1===a.length?length:0);
        const short=side===1&&e.d===2;
        const strong=e.enter||e.depth===4&&e.pace>.971;
        const depth=strong&&!short?3:2;
        const first=from>.53;
        const height=first&&!short&&e.pace>.914?2:
          (short&&from<.34||(!first&&(prev.d===e.d||e.pace<.932))?0:1);
        const cycle=.93+.11*(e.pace-.88)/.20;
        const lead=Math.min(.50*from,(first?.192:.121)*cycle);
        const fall=Math.min(lead*.845,Math.max(.066,(height+depth)*.024)*(.995+.04*(cycle-.93)));
        const span=Math.min(to*.495,(to>.42?.152:.124)*cycle);
        // Including the rounded descent and rebound, the deepest cel must
        // remain visible for a full 15 Hz sample, even in a fast burst.
        const hold=Math.max(.042,Math.min(span-.078,e.enter?.048:.028+(e.pace-.88)*.050));
        e.motion={height,depth,lead,fall,hold,span};
      }
    }
    function ease(x){return x*x*(3-2*x)}
    function pose(a,u){
      const n=find(a,u);
      const e=a[n+1]||a[0], lead=e.t+(n+1===a.length?length:0)-u;
      if(lead<e.motion.lead){
        const m=e.motion;
        let dy;
        if(lead>=m.fall)dy=-m.height*ease((m.lead-lead)/(m.lead-m.fall));
        else {
          const k=1-lead/m.fall;
          // Start gently and get faster towards actuation. Quantize once into cels.
          dy=-m.height+(m.depth+m.height)*k*k*(1.72-.72*k);
        }
        const y=Math.round(dy);
        if(!y)return 0;
        return e.d*7+(y<0?y+3:y+2);
      }
      if(n<0)return 0;
      const cur=a[n],age=u-cur.t,m=cur.motion;
      if(age>=m.span)return 0;
      if(age<=m.hold)return cur.d*7+2+m.depth;
      const v=(age-m.hold)/(m.span-m.hold);
      const y=Math.round(m.depth*(1-ease(v)));
      if(!y)return 0;
      return cur.d*7+(y===m.depth?2+y:y===2?6:7);
    }
    const bytes=new Uint32Array(EW*EH);
    const addr=Int32Array.from(art.project),bg=new Uint32Array(addr.length/2);
    const shade0=rgb(27,30,94),shade1=rgb(29,31,98),shade2=rgb(44,42,117),dim=rgb(57,61,135);
    for(let i=0;i<bg.length;i++){
      const k=addr[2*i+1],x=k%EW,y=(k/EW)|0;
      const red=Math.max(0,1-x/54-y/82);
      bg[i]=red>0?rgb(32+red*38,31+red*10,95+red*13):y>86?shade1:shade0;
    }
    let prevSig=-1;
    const delay=events[10].t-.22;
    function paint(t,enabled,emit,dirty,force){
      const u=(t+delay)%length;
      if(enabled.hands){
        emit('near',pose(hands[0],u));emit('far',pose(hands[1],u));
      }
      if(!enabled.terminal)return;
      let n=find(events,u);
      if(n<0)n=events.length-1;
      const e=events[n],age=u-e.t;
      let scroll=0;
      if(e.enter&&age<.13)scroll=Math.max(0,Math.round(8*(1-age/.13)**2));
      const caret=age<.43||age%.96<.51;
      const sig=n*32+scroll*2+Number(caret);
      if(!force&&prevSig===sig)return;
      prevSig=sig;
      bytes.fill(0);
      for(let i=-1;i<rows;i++){
        let row=source[(source.length+e.line+i-rows+1)%source.length];
        const y0=3+i*pitch+scroll;
        let current=i===rows-1,edge=current?row.stops[e.len]:EW;
        for(let y=0;y<8;y++){
          if(y+y0<2||y+y0>=EH)continue;
          let j=(y0+y)*EW;
          for(let x=0;x<EW;x++,j++){
            let id=x<edge?row.pixels[y*EW+x]:0;
            if(id===6)bytes[j]=dim;
            else if(id)bytes[j]=palette[id];
            else if(current)bytes[j]=shade2;
          }
          if(current&&caret&&y>0&&y<7)bytes[(y0+y)*EW+Math.min(102,edge+1)]=rgb(255,234,212);
        }
      }
      for(let i=0;i<bg.length;i++)dst[addr[i*2]]=bytes[addr[i*2+1]]||bg[i];
      dirty(180,236,306,381);
    }
    return {paint,length,events,hands,delay};
  }
  window.RainKeys=Object.freeze({create});
})();
