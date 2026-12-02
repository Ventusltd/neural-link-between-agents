function benchmark(){
 const norm=x=>((x%360)+360)%360,delta=(a,b)=>norm(a-b+180)-180,err=(a,b)=>Math.abs(delta(a,b));
 const dt=100, N=120, noise=[-8,6,-4,9,-2,5,-7,3,1,-3];
 const trace=(name,truth,observed,step=null)=>({name,step,rows:Array.from({length:N},(_,i)=>({t:i*dt,truth:norm(truth(i)),sample:norm(observed(i))}))});
 const traces=[
 trace("stationary-wrap",()=>0,i=>noise[i%10]),
 trace("boundary",()=>25,i=>25+noise[i%10]),
 trace("steady-turn",i=>350+i*2,i=>350+i*2+noise[i%10]),
 trace("reversal-180",i=>i<40?0:180,i=>(i<40?0:180)+noise[i%10],40),
 trace("reversal-90",i=>i<40?90:180,i=>(i<40?90:180)+noise[i%10],40),
 trace("isolated-spike",()=>0,i=>i===40?165:noise[i%10]),
 trace("constant-bias",()=>0,i=>20+noise[i%10]),
 trace("persistent-disturbance",()=>0,i=>i<40?noise[i%10]:150+noise[i%10])
 ];
 function estimator(kind){
  let history=[],value=null,pending=null;
  return {reset(){history=[];value=pending=null;},push(sample){
   if(sample===null){this.reset();return null;}
   if(kind==="raw")return sample;
   if(kind==="mean5"){
    history.push(sample);if(history.length>5)history.shift();
    let x=0,y=0;for(const a of history){x+=Math.cos(a*Math.PI/180);y+=Math.sin(a*Math.PI/180);}
    return Math.hypot(x,y)/history.length<0.15?null:norm(Math.atan2(y,x)*180/Math.PI);
   }
   if(value===null){value=sample;return value;}
   if(kind==="adaptive"&&err(sample,value)>=60){
    if(pending!==null&&err(sample,pending)<=25){value=sample;pending=null;return value;}
    pending=sample;return null;
   }
   pending=null;
   value=norm(value+(1-Math.exp(-dt/300))*delta(sample,value));return value;
  }};
 }
 function label(h,previous,hyst){if(h===null)return null;const a=err(h,0);if(!hyst)return a<=25?"ahead":"turn";return previous==="ahead"?(a>30?"turn":"ahead"):previous==="turn"?(a<20?"ahead":"turn"):a<=25?"ahead":"turn";}
 function metrics(kind,tr){
  const e=estimator(kind);let prev=null,hprev=null,changes=0,hchanges=0,unavailable=0,wrong=0,updates=0,last=null,sum=0,sq=0,max=0,available=0;
  const series=tr.rows.map(r=>{const v=e.push(r.sample),a=label(v,prev,false),b=label(v,hprev,true);
   if(a!==null&&prev!==null&&a!==prev)changes++;if(b!==null&&hprev!==null&&b!==hprev)hchanges++;prev=a;hprev=b;
   if(v===null){unavailable++;last=null;return null;}
   const x=err(v,r.truth);sum+=x;sq+=x*x;max=Math.max(max,x);available++;if(x>45)wrong++;
   if(last===null||err(last,v)>=1){updates++;last=v;}return x;
  });
  let settle=null;if(tr.step!==null){for(let i=tr.step;i<=series.length-5;i++){if(series.slice(i,i+5).every(x=>x!==null&&x<=10)){settle=(i-tr.step)*dt;break;}}}
  return {mae:sum/available,rmse:Math.sqrt(sq/available),max,unavailable,wrong,changes,hchanges,updates,settle};
 }
 let assertions=0;const check=(ok,name)=>{assertions++;if(!ok)throw Error(name)};
 const kinds=["raw","mean5","ema","adaptive"];
 const results=traces.map(tr=>({name:tr.name,methods:Object.fromEntries(kinds.map(k=>[k,metrics(k,tr)]))}));
 for(const k of kinds){let e=estimator(k);check(err(e.push(359),359)<1e-9,k+" initial");check(err(e.push(1),0)<=1.00000001,k+" wrap");check(e.push(null)===null,k+" reset");check(err(e.push(180),180)<1e-9,k+" restart");}
 let e=estimator("adaptive");e.push(0);check(e.push(180)===null,"suspend reversal");check(e.push(179)===179,"confirm reversal");e.reset();e.push(0);check(e.push(165)===null,"spike");check(e.push(1)!==null,"spike recovery");
 for(const tr of traces)for(const k of kinds){const m=metrics(k,tr);check(JSON.stringify(m)===JSON.stringify(metrics(k,tr)),tr.name+" "+k+" reproducible");check(Number.isFinite(m.mae)&&m.mae>=0&&m.mae<=180&&m.max<=180&&m.unavailable<=N,"bounded");}
 return {assertions,scenarios:traces.length,samples:N*traces.length,evaluations:N*traces.length*kinds.length,dt,results};
}
console.log(JSON.stringify(benchmark(), null, 2));
