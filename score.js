/* Transparent preference heuristic; not a road-safety or operating-status assessment. */
(function(root){
 const weights={balanced:{snow:45,wind:35,temp:20},powder:{snow:70,wind:20,temp:10},comfort:{snow:15,wind:50,temp:35}};
 const finite=x=>typeof x==='number'&&Number.isFinite(x);
 const clamp=x=>Math.max(0,Math.min(100,x));
 function calculate(d,priority='balanced'){
  if(!d||![d.snow,d.wind,d.high].every(finite)||d.snow<0||d.wind<0)return null;
  const w=weights[priority]||weights.balanced;
  const snow=clamp(d.snow/2.54/8*100),wind=clamp((40-d.wind)/35*100),temp=clamp(100-Math.abs(d.high-25)*3);
  return {total:Math.round((snow*w.snow+wind*w.wind+temp*w.temp)/100),snow:Math.round(snow),wind:Math.round(wind),temp:Math.round(temp)};
 }
 function compare(a,b,sort='score'){
  const val=x=>sort==='snow'?(finite(x.d?.snow)&&x.d.snow>=0?x.d.snow:-1):(x.score?.total??-1);
  return val(b)-val(a)||a.name.localeCompare(b.name);
 }
 const api={weights,calculate,compare};if(typeof module!=='undefined')module.exports=api;else root.SkiScore=api;
})(globalThis);
