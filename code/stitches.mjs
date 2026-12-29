// knit every pattern by its own instructions and compare with the picture
import fs from 'fs';const s=fs.readFileSync(new URL('./page.html',import.meta.url),'utf8');
const i=s.indexOf('const EASE='),j=s.indexOf('const OFF=');const PAT=new Function(s.slice(i,j)+';return PAT')();
let bad=0;for(const k in PAT){const p=PAT[k];if(['brioche','mesh','cable'].includes(k))continue;for(const w of [30,44,53]){const st=p.fit(w);if(!p.ok(st)){bad++;console.log('fit',k,w,st)}
 let prev=null;for(let r=1;r<=16;r++){let t=p.how(r)[0],seq=[];
  if(t==='照着织')seq=null;else if(t==='全部下针')seq=Array(st).fill('下');else if(t==='全部上针')seq=Array(st).fill('上');else{const u=[];for(const m of t.matchAll(/([下上])(\d)/g))for(let q=0;q<+m[2];q++)u.push(m[1]);seq=Array.from({length:st},(_,a)=>u[a%u.length])}
  const front=Array(st);for(let a=0;a<st;a++){const c=r%2?a:st-1-a;front[c]=seq?(r%2?+(seq[a]==='下'):+(seq[a]==='上')):prev[c]}
  for(let c=0;c<st;c++)if(+p.k(r,c,{st})!==front[c]){bad++;if(bad<6)console.log('differs',k,'st',st,'row',r,'col',c)}prev=front}}}
const c=PAT.cable,st=c.fit(44);let f=0;for(let r=1;r<=8;r++){const row=[];for(let x=0;x<st;x++)row.push(c.k(r,x,{st}));const e=r%2;const want=[];for(let x=0;x<st;x++)want.push(x<3||x>=st-3?e:((x-3)%8>1?1:0));if(row.join()!==want.join())f++}
console.log('patterns checked, mismatches:',bad,'cable st',st,'(st-8)%8=',(st-8)%8,'cable mismatches',f);
