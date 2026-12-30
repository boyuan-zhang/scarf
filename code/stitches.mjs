// Knits every row three ways and compares: from the book's short-hand (how), from the page's plain words, and from the picture rule (k).
// The book is worked the way hands work it: front rows right to left, back rows left to right, a knit on the back is a purl in front.
import fs from 'fs';const s=fs.readFileSync(new URL('./page.html',import.meta.url),'utf8'),cut=(a,b)=>s.slice(s.indexOf(a),s.indexOf(b));
let src='let S={};'+cut('const near=','const PAT={')+cut('const PAT={','/* ===== colour')+cut('const SAY=','const lerp=').replace(/function guide[\s\S]*?\n(?=function repeat)/,'')+';return{PAT,OLD,row,plainly,aloud,howNow,set:x=>{S=x}}';const G=new Function(src)();
let rows=0,bad=0;const no=(...a)=>{bad++;if(bad<12)console.log(...a)},open=h=>h.say?null:h.all?null:[...h.pre,...Array(h.n).fill(h.unit).flat(),...h.post].flatMap(([k,n])=>Array(n).fill(k));
const book=(t,st,prev)=>{if(t==='照着织')return prev.slice().reverse().map(x=>x==='k'?'p':'k');if(t==='全部下针')return Array(st).fill('k');if(t==='全部上针')return Array(st).fill('p');const u=[];for(const m of t.matchAll(/([下上])(\d)/g))for(let q=0;q<+m[2];q++)u.push(m[1]==='下'?'k':'p');return Array.from({length:st},(_,a)=>u[a%u.length])};
const front=(L,r)=>r%2?L.slice().reverse().map(x=>+(x==='k')):L.map(x=>+(x==='p'));   // what this row looks like from the front, left to right
const cloth={};
for(const k in G.PAT){const p=G.PAT[k];for(const w of [24,37,44,56]){const st=p.fit(w,{});const S={pat:k,st,from:1,v:1};G.set(S);let prev=null;for(let r=1;r<=24;r++){rows++;const L=G.row(r),h=G.howNow(r),got=h.all?Array(L.length).fill(h.all):open(h);if(got.join('')!==L.join(''))no('words differ from the row',k,st,r);
  const wide=L.reduce((a,x)=>a+(x==='x'?6:1),0);if(wide!==st)no('row is not',st,'wide',k,r,wide);
  if(!['brioche','mesh','cable'].includes(k)){const seq=book(p.how(r)[0],st,prev);if(seq.join('')!==L.join(''))no('book and page differ',k,st,r,p.how(r)[0],L.slice(0,12).join(''));const F=front(seq,r);if(F.some((v,x)=>v!==+!!p.k(r,st-1-x,S)))no('the cloth is not the one in the picture',k,st,r);(cloth[k+st]=cloth[k+st]||[]).push(F);prev=L}}}}
// what each cloth must look like, whoever wrote the rows
const C=k=>cloth[k+G.PAT[k].fit(44)],same=(a,b,d=0)=>a.every((v,x)=>x-d<0||x-d>=a.length||v===b[x-d]);
for(const k of ['rib1','rib2','rib3'])if(!C(k).every(r=>same(r,C(k)[0])))no(k,'columns do not stay in place');
if(!C('garter').every((r,i)=>r.every(v=>v===+(i%2===0))))no('garter');if(!C('stock').every(r=>r.every(v=>v===1)))no('plain');
const T=C('twill');for(let i=0;i+2<T.length;i++)if(!same(T[i+2],T[i],1))no('twill does not lean to the right at row',i+1);
if(!C('seed').every((r,i,a)=>r.every((v,x)=>(x+1>=r.length||v!==r[x+1])&&(!a[i+1]||v!==a[i+1][x]))))no('seed');
const M=C('moss2');for(let i=0;i<M.length;i++){if(i%2===0&&!same(M[i],M[i+1]))no('moss2 rows do not come in pairs');if(i+2<M.length&&!M[i].every((v,x)=>v!==M[i+2][x]))no('moss2 does not change after two rows')}
const Q=C('check');for(let i=0;i+4<Q.length;i++)if(!Q[i].every((v,x)=>v!==Q[i+4][x]))no('check');
// brioche: every pair made on one row is knitted together on the next, and nothing is slipped twice
for(const v of [1,undefined]){G.set({pat:'brioche',st:24,from:1,v});for(let r=1;r<9;r++){const a=G.row(r).slice().reverse(),b=G.row(r+1);b.forEach((x,i)=>{if((a[i]==='s')!==(x==='b'))no('brioche row',r+1,'stitch',i+1,a[i],x)})}if((G.row(1)[0]==='s')!==!!v)no('brioche order',v)}
// scarves begun under the old rules keep them
const was={twill:r=>r%2?['下2 上2','上1 下2 上1','上2 下2','下1 上2 下1'][((r-1)%8)/2]:'照着织',moss2:r=>(r-1)%4<2?'下1 上1':'上1 下1'};
for(const k in was){const st=G.OLD[k].ok(26)?26:28;G.set({pat:k,st,from:1});let prev=null;for(let r=1;r<=16;r++){rows++;const L=G.row(r);if(book(was[k](r),st,prev).join('')!==L.join(''))no('an old scarf changed its rows',k,r);prev=L}}
for(const [k,st,r] of [['cable',56,1],['cable',56,2],['cable',56,7],['mesh',36,1],['brioche',36,2],['twill',48,3]]){G.set({pat:k,st,from:1,v:1});console.log(G.aloud(G.howNow(r)))}
console.log(rows,'rows checked,',bad,'wrong');process.exit(bad?1:0);
