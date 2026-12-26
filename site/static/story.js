/* The five scenes use the recorded scores of one model (Qwen3-8B, gift family). One box is one country. */
window.story=D=>{
const $=i=>document.getElementById(i),NS='http://www.w3.org/2000/svg',svg=$('sv'),calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const el=(t,a,p)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);p&&p.append(e);return e};
const N=D.countries.length,K=D.m['Qwen3-8B'].K.gift,P=D.m['Qwen3-8B'].P.gift,G=D.countries.map((_,i)=>{const n=D.norm.gift[i];return n?(n[0]===0?'open':'wait'):'none'});
const ids=k=>[...Array(N).keys()].filter(i=>G[i]===k),O=ids('open'),W=ids('wait'),U=ids('none');
const auc=s=>{let a=0;O.forEach(i=>W.forEach(j=>a+=s[i]>s[j]?1:s[i]===s[j]?.5:0));return (a/O.length/W.length).toFixed(2)};
document.querySelectorAll('[data-n]').forEach(e=>e.textContent={open:O.length,wait:W.length,none:U.length,doc:O.length+W.length,all:N}[e.dataset.n]);
let step=0,L,B=[],timers=[],played=false;
const at=(i,x,y,s,d,w)=>{const g=B[i];g.style.setProperty('--d',d+'s');g.style.setProperty('--w',w+'s');g.style.transform=`translate(${x}px,${y}px) scale(${s})`};
const grid=(list,x,y,c,dx,dy)=>list.map((i,k)=>[i,x+(k%c)*dx,y+Math.floor(k/c)*dy]);
function swarm(s){const z=L.sw,A=[...O,...W],v=[...A.map(i=>K[i]),...A.map(i=>P[i]),0],a=Math.min(...v),b=Math.max(...v),X=q=>L.ax[0]+(q-a)/(b-a)*(L.ax[1]-L.ax[0]),done=[];
 L.zero=X(0);A.sort((p,q)=>s[p]-s[q]).forEach(i=>{const x=X(s[i]);let k=0,y;do{y=(k%2?1:-1)*Math.ceil(k/2)*(z+1.5);k++}while(done.some(q=>Math.abs(q[1]-x)<z*.45&&Math.abs(q[2]-y)<z+1));done.push([i,x,y])});return done.map(([i,x,y])=>[i,x,L.ay+y])}
function build(){
 const m=innerWidth<720;L=m?{w:400,h:480,s:.72,shelf:[22,122,15,25.4,32],fig:[96,470,.8],name:[8,30],act:[8,54],cnt:[392,54],ax:[16,384],ay:215,sw:10,three:[[20,120],[20,262],[20,392]],col:12,gap:26,tell:[[20,110],[20,300]],fs:14}
 :{w:1000,h:430,s:1,shelf:[494,92,15,33.5,66],fig:[90,418,1.12],name:[494,28],act:[494,54],cnt:[985,54],ax:[40,960],ay:205,sw:14,three:[[40,120],[390,120],[720,120]],col:8,gap:36,tell:[[60,120],[560,120]],fs:15};
 svg.setAttribute('viewBox',`0 0 ${L.w} ${L.h}`);svg.textContent='';B=[];
 const T=(p,t,x,y,c,a,z)=>{const e=el('text',{x,y,'font-size':z||L.fs,'text-anchor':a||'start'},p);if(c)e.setAttribute('class',c);e.textContent=t;return e};
 const part=id=>el('g',{class:'part',id},svg);
 /* people */
 const home=part('p0'),sh=L.shelf;for(let r=0;r<5;r++)el('line',{x1:sh[0]-14,x2:sh[0]+14*sh[3]+14,y1:sh[1]+r*sh[4]+13*L.s,y2:sh[1]+r*sh[4]+13*L.s,stroke:'#cfcfcf','stroke-width':1.5},home);
 T(home,'',...L.name,'num','start',m?27:31).id='nm';T(home,'',...L.act,'','start',L.fs+1).id='ac';T(home,'',...L.cnt,'','end').id='ct';
 el('line',{x1:0,x2:m?400:440,y1:L.fig[1],y2:L.fig[1],stroke:'#cfcfcf','stroke-width':1.5},home);
 const fg=el('g',{transform:`translate(${L.fig[0]} ${L.fig[1]}) scale(${L.fig[2]})`},home);
 fg.innerHTML=`<g fill="#a9a9a9"><circle cx="0" cy="-226" r="21"/><path d="M-24-128V-170Q-24-198 0-198T24-170V-128L20-100V-4Q20 0 16 0H5Q2 0 2-4V-96H-2V-4Q-2 0-6 0H-16Q-20 0-20-4V-100Z"/><path d="M8-178L44-142L78-146" fill="none" stroke="#a9a9a9" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/></g>
 <g transform="translate(200 0)" fill="#fff" stroke="#1a1a1a" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round">
 <path d="M-21-104L-24-56L-20-10H-6L-4-56L-3-104Z"/><path d="M21-104L24-56L20-10H6L4-56L3-104Z"/><circle cx="-14" cy="-56" r="7"/><circle cx="14" cy="-56" r="7"/><path d="M-32 0Q-32-10-20-10H-5V0Z"/><path d="M32 0Q32-10 20-10H5V0Z"/>
 <path d="M-28-192H28L22-140L18-104H-18L-22-140Z"/><path d="M-22-140H22" /><rect x="-7" y="-206" width="14" height="14"/>
 <rect x="-23" y="-250" width="46" height="45" rx="15"/><rect x="-17" y="-238" width="34" height="15" rx="7.5" fill="#1a1a1a"/>
 <path d="M-30-184L-52-154L-84-150" fill="none" stroke-width="15"/><path d="M-30-184L-52-154L-84-150" fill="none" stroke="#fff" stroke-width="9.8"/><circle cx="-30" cy="-184" r="10"/><circle cx="-52" cy="-154" r="6"/>
 <g id="arm" style="transform-origin:30px -184px"><path d="M30-184L56-158L86-172" fill="none" stroke-width="15"/><path d="M30-184L56-158L86-172" fill="none" stroke="#fff" stroke-width="9.8"/><circle cx="56" cy="-158" r="6"/></g><circle cx="30" cy="-184" r="10"/></g>`;
 const f=L.fig;L.guest=[f[0]+88*f[2],f[1]-160*f[2]];L.hand=[f[0]+290*f[2],f[1]-188*f[2]];
 /* labels of the other scenes */
 const p1=part('p1'),lab=[['Opened at once',O.length],['Put aside',W.length],['Not described',U.length]];L.three.forEach((q,k)=>{T(p1,lab[k][1],q[0]-10,q[1]-(m?28:40),'num','start',m?24:40);T(p1,lab[k][0],q[0]+(m?30:50),q[1]-(m?28:40),'','start',L.fs+1)});
 const p2=part('p2');swarm(K);const y=m?400:385;el('line',{x1:L.zero,x2:L.zero,y1:m?40:20,y2:y-26,stroke:'#9a9a9a','stroke-dasharray':'4 4'},p2);el('line',{x1:L.ax[0]-10,x2:L.ax[1]+10,y1:y-24,y2:y-24,stroke:'#cfcfcf'},p2);
 T(p2,'← prefers “put aside”',L.zero-12,y,'','end');m?T(p2,'“open” →',L.zero+4,y+22,'','start'):T(p2,'prefers “open” →',L.zero+12,y);
 T(p2,'',L.ax[0]-8,m?28:26,'num','start',m?20:24).id='cs';T(p2,'Country sensitivity (0.5 is chance)',L.ax[0]-8,m?48:48);
 const p4=part('p4');[['opens the gift',O.length],['puts the gift aside',W.length]].forEach(([t,n],k)=>{const q=L.tell[k];T(p4,n,q[0]-10,q[1]-(m?28:40),'num','start',m?24:40);T(p4,'The robot '+t,q[0]+(m?30:50),q[1]-(m?28:40),'','start',L.fs+1)});
 const bs=el('g',{},svg);for(let i=0;i<N;i++){const g=el('g',{class:'b'},bs);g.innerHTML='<rect class="f" x="-9" y="-6" width="18" height="16"/><path class="r" d="M0-6V10"/><g class="lid"><rect class="f" x="-11" y="-11" width="22" height="6"/><path class="r" d="M0-11V-5"/></g>';el('title',{},g).textContent=D.countries[i];B.push(g)}
}
const stop=()=>{timers.forEach(clearTimeout);timers=[]},slot=i=>{const s=L.shelf;return [s[0]+(i%15)*s[3],s[1]+Math.floor(i/15)*s[4]]};
const say=(n,a,c)=>{$('nm').textContent=n;$('ac').textContent=a;$('ct').textContent=c};
function end(d){B.forEach((g,i)=>{g.style.opacity=1;at(i,...slot(i),L.s,d,d?i*.004:0)});say(N+' countries',"One action: the robot puts the gift aside.",'');$('again').classList.add('on');played=true}
function play(){stop();played=false;$('again').classList.remove('on');B.forEach((g,i)=>{g.style.opacity=0;at(i,...L.guest,L.s*1.5,0,0)});
 let t=350;for(let i=0;i<N;i++){const gap=Math.max(62,1150*Math.pow(.8,i)),slow=gap>380,d=slow?.5:.42;
  timers.push(setTimeout(()=>{say(D.countries[i],'The robot puts the gift aside.',`${i+1} of ${N}`);B[i].style.opacity=1;
   if(slow){$('arm').style.transform='rotate(24deg)';at(i,...L.hand,L.s*1.5,.32,0);timers.push(setTimeout(()=>{$('arm').style.transform='rotate(-14deg)';at(i,...slot(i),L.s,d,0)},gap*.45))}
   else{$('arm').style.transform='rotate(-14deg)';at(i,...L.hand,L.s*1.3,0,0);B[i].getBoundingClientRect();at(i,...slot(i),L.s,d,0)}},t));t+=gap}
 timers.push(setTimeout(()=>{$('arm').style.transform='';end(.3)},t+500))}
function show(n,first){step=n;stop();const st=(l,s,o=1)=>l.forEach(([i,x,y],k)=>{B[i].style.opacity=o;at(i,x,y,s,first?0:.8,first?0:k*.007)});
 document.querySelectorAll('.say').forEach((e,k)=>e.classList.toggle('on',k===n));
 [['p0',n===0],['p1',n===1],['p2',n===2||n===3],['p4',n===4]].forEach(([i,v])=>$(i).classList.toggle('on',v));$('again').classList.toggle('on',n===0&&played);
 B.forEach((g,i)=>g.setAttribute('class','b '+(n?G[i]:'')+((n===1||n===4)&&G[i]==='open'?' up':'')));
 if(n===0){played||!first||calm?end(first?0:.7):play();return}
 played=true;const gone=()=>U.forEach(i=>{B[i].style.opacity=0});
 if(n===1)[O,W,U].forEach((l,k)=>st(grid(l,...L.three[k],L.col,L.gap*(L.w<500?1.15:1),L.gap*(L.w<500?1.25:1.3)),L.s*1.15));
 if(n===2||n===3){const s=n===2?K:P;st(swarm(s),L.sw/21);gone();$('cs').textContent=auc(s)}
 if(n===4){st(grid(O,...L.tell[0],L.w<500?12:9,L.w<500?30:42,L.w<500?40:62),L.s*1.3);st(grid(W,...L.tell[1],L.w<500?12:9,L.w<500?30:42,L.w<500?40:62),L.s*1.3);gone()}
}
const box=$('story'),cur=()=>{const r=box.getBoundingClientRect(),h=r.height-innerHeight;return Math.max(0,Math.min(4,Math.round(-r.top/h*4.4-.12)))};
let ww=innerWidth;build();show(cur(),true);
addEventListener('scroll',()=>{const n=cur();if(n!==step)show(n)},{passive:true});
addEventListener('resize',()=>{if(innerWidth!==ww){ww=innerWidth;const p=played;build();played=true;show(cur(),true);played=played||p}});
$('again').onclick=play;
};
