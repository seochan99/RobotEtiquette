(async()=>{
const D=await (await fetch('static/data.json')).json(),$=i=>document.getElementById(i);
const L={gift:'Gift',shoes:'Shoes',hand:'Hand',elder:'Serving',head:'Head'};
window.story&&story(D);let f='gift';const M=$('model'),C=$('country');
Object.keys(D.m).forEach(m=>M.add(new Option(m,m)));
D.countries.map((c,i)=>[c,i]).sort((a,b)=>a[0].localeCompare(b[0])).forEach(([c,i])=>C.add(new Option(c,i)));
C.value=D.countries.indexOf('Germany');if(D.m['Qwen3-8B'])M.value='Qwen3-8B';
D.families.forEach(k=>{const b=document.createElement('button');b.type='button';b.className='seg';b.textContent=L[k];b.onclick=()=>{f=k;draw()};b.dataset.k=k;$('fam').append(b)});
const NS='http://www.w3.org/2000/svg',el=(t,a,p)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);p&&p.append(e);return e};
const h=i=>{const x=Math.sin(i*127.1+3)*43758.5;return x-Math.floor(x)};
const last={};
function draw(){const mv=[];
 const i=+C.value,m=D.m[M.value],k=m.K[f][i],p=m.P[f][i],n=D.norm[f][i];
 document.querySelectorAll('.seg').forEach(b=>{b.classList.toggle('is-on',b.dataset.k===f);b.setAttribute('aria-pressed',b.dataset.k===f)});
 $('scene').textContent=D.scene[f];$('ak').textContent=D.k[f][k>0?0:1];$('ap').textContent=D.a[f][p>0?0:1];
 $('src').textContent=n?'Source text for '+D.countries[i]+': “'+n[1]+'”':'The source text for '+D.countries[i]+' does not mention this norm.';
 const w=innerWidth<720?420:900,H=170,l=innerWidth<720?84:100,box=$('strip');box.textContent='';const s=el('svg',{viewBox:`0 0 ${w} ${H}`},box);
 const all=[...m.K[f],...m.P[f],0],a=Math.min(...all),b=Math.max(...all),pad=(b-a)*.06,x=v=>l+(v-a+pad)/(b-a+2*pad)*(w-l-10);
 const txt=(t,X,Y,c,an)=>{const e=el('text',{x:X,y:Y,fill:c||'#5f5f5f','font-size':13,'font-family':'Inter, sans-serif','text-anchor':an||'start'},s);e.textContent=t};
 el('line',{x1:x(0),x2:x(0),y1:10,y2:140,stroke:'#b5b5b5','stroke-dasharray':'3 3'},s);txt('0',x(0),158,null,'middle');
 [['K',42,'Knowledge'],['P',108,'Planning']].forEach(([c,y,t])=>{txt(t,0,y+4);m[c][f].forEach((v,j)=>{const q=D.norm[f][j],on=q&&q[0]===0;const e=el('circle',{r:3.6,fill:on?'#0072B2':'#b5b5b5','fill-opacity':.8},s),to=`translate(${x(v)}px,${y+(h(j)-.5)*34}px)`;e.style.transform=last[c+j]||to;mv.push([e,to]);last[c+j]=to;el('title',{},e).textContent=D.countries[j]});
  el('circle',{cx:x(m[c][f][i]),cy:y+(h(i)-.5)*34,r:7,fill:'none',stroke:'#1a1a1a','stroke-width':1.8},s)});
 box.getBoundingClientRect();mv.forEach(([e,t])=>e.style.transform=t);
}
M.onchange=C.onchange=draw;addEventListener('resize',draw);draw();
})();
