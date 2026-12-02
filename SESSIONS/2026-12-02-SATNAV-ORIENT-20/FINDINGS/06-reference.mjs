function benchmark(){
 const norm=x=>((x%360)+360)%360;
 const delta=(a,b)=>norm(a-b+180)-180;
 const valid=x=>Number.isFinite(x);
 const sigma=h=>Math.hypot(.26,5417/h);
 function convert(s,m){
  const fail=reason=>({state:"unavailable",reason,heading:null,map:"north-up"});
  if(!s||!valid(s.heading)||s.heading<0||s.heading>=360||!valid(s.accuracy)||s.accuracy<0||s.accuracy>30||s.fresh!==true)return fail("sensor");
  if(s.disturbed===true)return fail("disturbance");
  if(s.reference==="true"&&s.verifiedTrue===true)return {state:"available",heading:s.heading,budget:s.accuracy,map:"eligible"};
  if(s.reference!=="magnetic")return fail("reference");
  if(!m||m.model!=="WMM2025"||m.verified!==true||m.applicable!==true||!valid(m.year)||m.year<2025||m.year>=2030||!valid(m.D)||Math.abs(m.D)>180||!valid(m.H)||m.H<0||!valid(m.extra)||m.extra<0)return fail("model");
  if(m.H<2000)return fail("blackout");
  if(m.H<6000)return fail("caution");
  const budget=s.accuracy+2*sigma(m.H)+m.extra;
  if(budget>30)return fail("budget");
  return {state:"available",heading:norm(s.heading+m.D),budget,map:"eligible"};
 }
 let passed=0;function check(v,label){if(!v)throw Error(label);passed++}
 const s={heading:90,accuracy:5,reference:"magnetic",fresh:true};
 const m={model:"WMM2025",verified:true,applicable:true,year:2026.92,D:0,H:20000,extra:1};
 let maxCorrected=0,maxUncorrected=0,sumRaw=0,sweep=0;
 for(let h=0;h<360;h++)for(const D of [-120,-30,-5,0,5,30,120]){
  const out=convert({...s,heading:h},{...m,D});
  let expected=h+D;if(expected<0)expected+=360;if(expected>=360)expected-=360;
  check(out.state==="available","available");check(out.heading===expected,"sign/wrap");
  let target=expected+90;if(target>=360)target-=360;
  check(delta(target,out.heading)===90,"relative target");
  const rawErr=Math.abs(delta(h,expected)),correctedErr=Math.abs(delta(out.heading,expected));
  sumRaw+=rawErr;maxUncorrected=Math.max(maxUncorrected,rawErr);maxCorrected=Math.max(maxCorrected,correctedErr);sweep++;
 }
 const cases=[
 ["missing model",s,null,"model"],["unknown reference",{...s,reference:"sensor"},m,"reference"],["unverified true",{...s,reference:"true"},m,"reference"],["old epoch",s,{...m,year:2024.99},"model"],["expired",s,{...m,year:2030},"model"],["wrong model",s,{...m,model:"unknown"},"model"],["unverified coefficients",s,{...m,verified:false},"model"],["wrong location",s,{...m,applicable:false},"model"],["missing D",s,{...m,D:null},"model"],["D outside",s,{...m,D:181},"model"],["H missing",s,{...m,H:null},"model"],["H negative",s,{...m,H:-1},"model"],["blackout",s,{...m,H:1999},"blackout"],["caution start",s,{...m,H:2000},"caution"],["caution end",s,{...m,H:5999},"caution"],["negative accuracy",{...s,accuracy:-1},m,"sensor"],["absent accuracy",{...s,accuracy:null},m,"sensor"],["stale",{...s,fresh:false},m,"sensor"],["invalid angle",{...s,heading:360},m,"sensor"],["excess budget",{...s,accuracy:29},m,"budget"],["known disturbance",{...s,disturbed:true},m,"disturbance"],["missing extra",s,{...m,extra:null},"model"]];
 for(const [name,a,b,reason] of cases){const out=convert(a,b);check(out.reason===reason,name);check(out.heading===null&&out.map==="north-up",name+" fallback");}
 const trueOut=convert({...s,reference:"true",verifiedTrue:true}, {...m,D:20});check(trueOut.heading===90,"no double correction");
 check(convert(s,{...m,H:6000}).state==="available","6000 boundary");
 check(convert(s,{...m,year:2025}).state==="available","2025 boundary");
 check(convert(s,{...m,year:2029.999}).state==="available","2029 boundary");
 let severe=0,suppressed=0;
 for(let i=0;i<120;i++){const truth=0,D=12,bias=i>=40?150:0,heading=norm(truth-D+bias);const out=convert({...s,heading},{...m,D});if(Math.abs(delta(out.heading,truth))>45)severe++;const guarded=convert({...s,heading,disturbed:i>=40},{...m,D});if(guarded.heading===null)suppressed++;}
 check(severe===80,"persistent bias survives");check(suppressed===80,"known bias suppressed");
 const uncertainties=[2000,6000,10000,20000,40000].map(H=>({H,sigma:sigma(H)}));
 check(uncertainties.every((v,i)=>i===0||v.sigma<uncertainties[i-1].sigma),"uncertainty decreases");
 return {passed,sweep,gateCases:cases.length,maxCorrected,maxUncorrected,meanUncorrected:sumRaw/sweep,severe,suppressed,uncertainties};
}
console.log(JSON.stringify(benchmark(),null,2));
