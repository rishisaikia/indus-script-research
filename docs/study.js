// [from, to, count, integer weight] from results/h39.csv. 0 marks a boundary.
'use strict';
const data=[[0,60,0,0],[0,231,0,0],[0,235,0,0],[0,240,1,422088114],[0,390,47,808498026],[0,590,4,618972479],[0,740,406,862586649],[0,745,0,0],[0,920,2,556855267],[60,0,1,201448061],[60,231,0,0],[60,235,0,0],[60,240,0,0],[60,390,0,0],[60,590,0,0],[60,740,0,0],[60,745,0,0],[60,920,28,820406028],[231,0,4,329536751],[231,60,5,605987392],[231,235,2,507850161],[231,240,2,490665838],[231,390,0,0],[231,590,0,0],[231,740,0,0],[231,745,0,0],[231,920,0,0],[235,0,29,524390418],[235,60,8,652900165],[235,231,0,0],[235,240,3,530965472],[235,390,0,0],[235,590,1,480956276],[235,740,0,0],[235,745,2,717493311],[235,920,0,0],[240,0,16,465347758],[240,60,0,0],[240,231,0,0],[240,235,22,747071784],[240,390,0,0],[240,590,0,0],[240,740,2,334825905],[240,745,0,0],[240,920,0,0],[390,0,4,329536751],[390,60,0,0],[390,231,0,0],[390,235,0,0],[390,240,0,0],[390,590,23,793722941],[390,740,0,0],[390,745,0,0],[390,920,2,556855267],[590,0,13,444803466],[590,60,0,0],[590,231,0,0],[590,235,5,599104779],[590,240,0,0],[590,390,0,0],[590,740,0,0],[590,745,0,0],[590,920,0,0],[740,0,1,201448061],[740,60,1,445973145],[740,231,1,548188814],[740,235,2,507850161],[740,240,6,600032703],[740,390,15,694353999],[740,590,3,590272595],[740,745,0,0],[740,920,5,648255118],[745,0,3,301996125],[745,60,2,514707911],[745,231,0,0],[745,235,0,0],[745,240,0,0],[745,390,0,0],[745,590,0,0],[745,740,1,268965385],[745,920,0,0],[920,0,35,543105093],[920,60,1,445973145],[920,231,0,0],[920,235,0,0],[920,240,0,0],[920,390,0,0],[920,590,0,0],[920,740,0,0],[920,745,0,0]];
const signs=[60,231,235,240,390,590,740,745,920];
const recorded=[740,390,590,231,240,235,745,60,920];
const transitions=new Map(data.map(([x,y,n,w])=>[x+'-'+y,{n,w}]));
function solve(hard){
  const memo=new Map();
  function weight(x,y){
    const edge=transitions.get(x+'-'+y);
    if(!hard)return edge.w;
    return (!x||!y||edge.n>0)?0:-Infinity;
  }
  function visit(mask,last){
    if(mask===0)return {score:weight(last,0),order:[],ties:1};
    const key=mask*1000+last;
    if(memo.has(key))return memo.get(key);
    let best={score:-Infinity,order:[],ties:0};
    signs.forEach((x,i)=>{
      if(!(mask&(1<<i)))return;
      const w=weight(last,x);
      if(!Number.isFinite(w))return;
      const rest=visit(mask^(1<<i),x), score=w+rest.score;
      if(score>best.score)best={score,order:[x,...rest.order],ties:rest.ties};
      else if(score===best.score)best.ties+=rest.ties;
    });
    memo.set(key,best);
    return best;
  }
  return visit((1<<signs.length)-1,0);
}
function draw(mode){
  const hard=mode==='hard';
  const {order,ties}=solve(hard);
  const same=order.join()===recorded.join() && ties===1;
  const accent=hard?'#ffbe92':'#a0d9c0';
  const focus=hard?[231,240]:[590,231];
  let body='';
  signs.forEach((n,i)=>{
    const x=i*50+25,y=order.indexOf(n)*50+25,high=focus.includes(n);
    body+='<path d="M'+x+' 32 C'+x+' 95 '+y+' 69 '+y+' 132" fill="none" stroke="'+(high?accent:'#8faaa4')+'" stroke-width="'+(high?2.6:1.3)+'"/>';
  });
  [signs,order].forEach((row,r)=>row.forEach((n,i)=>{
    const x=i*50+3,y=r*132,high=focus.includes(n);
    body+='<rect x="'+x+'" y="'+y+'" width="44" height="32" rx="4" fill="'+(high?accent:r?'#f7f2e6':'#29504b')+'"/><text x="'+(x+22)+'" y="'+(y+21)+'" text-anchor="middle" font-family="monospace" font-size="15" fill="'+(r||high?'#102d2a':'white')+'">'+String(n).padStart(3,'0')+'</text>';
  }));
  document.querySelector('#map').innerHTML='<svg viewBox="0 0 450 164" role="img" aria-label="Input '+signs.join(', ')+'. Output '+order.join(', ')+'.">'+body+'</svg>';
  document.querySelector('#response').innerHTML=same?'<b>Exact match.</b> The model allows 590 followed by 231, even though that pair never occurred in the training lines. Try requiring every pair to have appeared.':'<b style="color:#ffbe92">One possible order, and it’s wrong.</b> Requiring every pair to appear in training rules out the recorded order. The only surviving sequence begins with 231 instead of 740.';
  document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===mode)));
}
document.querySelectorAll('[data-mode]').forEach(b=>b.addEventListener('click',()=>draw(b.dataset.mode)));
draw('soft');
const target=document.querySelector('#target');
function bars(){
  const [n,...scores]=[[50,15,5,3],[163,17,10,4],[45,12,4,3],[133,21,9,3]][target.selectedIndex];
  document.querySelector('#bars').innerHTML=['Original training lines','Best of 999 position shuffles','Excluding sources sharing 3+ signs'].map((label,i)=>'<div class="bar"><span>'+label+'</span><b>'+scores[i]+' / '+n+'</b></div><div class="track"><div style="width:'+scores[i]*100/n+'%"></div></div>').join('');
}
bars();target.addEventListener('change',bars);
