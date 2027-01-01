// v3 (ENTRY 011+): LEVEL tag on the hook, big-number body slides, disclaimer on the close.
// Hooks: window.__H (array) or window.__HM keyed by entry number.
await (async()=>{
const K=JSON.parse(localStorage.getItem('ndchLedgerKit'));
const A2=localStorage.getItem('ndchA2');
const b64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
const f=new FontFace('LAnton',b64(A2).buffer); await f.load(); document.fonts.add(f);
const logo=new Image(); logo.src='data:image/webp;base64,'+K.L; await logo.decode();
const W=1080,H=1350,G='#E8B648',WH='#F2F2F2',GR='#8A8A8A',BG='#0A0A0A',UI='"Segoe UI","Helvetica Neue",Arial,sans-serif';
const E=window.__ENTRIES;
const imgs=[...document.querySelectorAll('img')].filter(i=>i.naturalWidth>=800&&/Generated/.test(i.alt));
const uniq=[];for(const i of imgs){if(!uniq.find(u=>u.src===i.src))uniq.push(i)}
const hooks=window.__H||E.map(e=>window.__HM[e.n]);
function wrap(ctx,t,maxW){const w=t.split(' ');const L=[];let c='';for(const x of w){const n=c?c+' '+x:x;if(ctx.measureText(n).width>maxW&&c){L.push(c);c=x}else c=n}if(c)L.push(c);return L}
function chev(ctx,x,y,s,col){ctx.strokeStyle=col;ctx.lineWidth=s/4;ctx.beginPath();ctx.moveTo(x,y-s/2);ctx.lineTo(x+s/2,y);ctx.lineTo(x,y+s/2);ctx.stroke()}
function frame(ctx,e,n){ctx.fillStyle=BG;ctx.fillRect(0,0,W,H);
 ctx.fillStyle='#262626';ctx.fillRect(90,72,900,5);ctx.fillStyle=G;ctx.fillRect(90,72,900*n/10,5);
 ctx.font='600 26px '+UI;ctx.fillStyle=GR;ctx.textBaseline='middle';ctx.textAlign='left';ctx.fillText('NDCH LEDGER  |  ENTRY '+e.n,90,1272);
 ctx.textAlign='right';ctx.fillText(n+' / 10',990,1272);ctx.textAlign='left';
 const lw=52;ctx.drawImage(logo,W/2-lw/2,1272-lw/2,lw,lw*logo.height/logo.width)}
function save(cv,name){return new Promise(r=>cv.toBlob(b=>{const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(r,350)},'image/png'))}
const out=[];
for(let k=0;k<E.length;k++){const e=E[k];const im=hooks[k];
 for(let n=1;n<=10;n++){const cv=document.createElement('canvas');cv.width=W;cv.height=H;const c=cv.getContext('2d');
  if(n===1){c.fillStyle=BG;c.fillRect(0,0,W,H);const s=Math.max(W/im.width,H/im.height);const iw=im.width*s,ih=im.height*s;c.drawImage(im,(W-iw)/2,(H-ih)/2,iw,ih);
   const g=c.createLinearGradient(0,620,0,H);g.addColorStop(0,'rgba(10,10,10,0)');g.addColorStop(0.45,'rgba(10,10,10,0.82)');g.addColorStop(1,'rgba(10,10,10,0.96)');c.fillStyle=g;c.fillRect(0,620,W,H-620);
   let fs=136;c.font=fs+'px LAnton';while(Math.max(...e.hook.map(l=>c.measureText(l).width))>940){fs-=2;c.font=fs+'px LAnton'}
   const lh=fs*1.04;const total=lh*e.hook.length;const top=1170-total;
   const lw=104,ly=top-80;c.drawImage(logo,W/2-lw/2,ly-lw/2,lw,lw*logo.height/logo.width);if(e.level){c.font='800 30px '+UI;c.fillStyle=G;c.textAlign='center';c.textBaseline='middle';c.letterSpacing='5px';c.shadowColor='rgba(0,0,0,0.95)';c.shadowBlur=18;for(let q=0;q<3;q++)c.fillText(e.level,W/2,ly-92);c.shadowBlur=0;c.shadowColor='transparent';c.letterSpacing='0px'}
   c.fillStyle=G;c.fillRect(150,ly-1,W/2-lw/2-170,2);c.fillRect(W/2+lw/2+20,ly-1,W/2-lw/2-170,2);
   c.font=fs+'px LAnton';c.fillStyle=G;c.textAlign='center';c.textBaseline='alphabetic';e.hook.forEach((l,i)=>c.fillText(l,W/2,top+lh*(i+1)-fs*0.12));
   c.font='800 30px '+UI;c.fillStyle=WH;c.textBaseline='middle';const sw=c.measureText('SWIPE').width;c.fillText('SWIPE',W/2-12,1238);chev(c,W/2+sw/2-2,1238,18,WH);
  } else {frame(c,e,n);c.textBaseline='alphabetic';c.textAlign='left';
   if(n===2){c.font='800 66px '+UI;c.fillStyle=WH;const L=wrap(c,e.rehook,900);L.forEach((l,i)=>c.fillText(l,90,330+i*84));const y=330+L.length*84+30;c.font='800 30px '+UI;c.fillStyle=G;c.fillText('SWIPE',90,y);chev(c,90+c.measureText('SWIPE').width+16,y-11,18,G)}
   else if(n<=8){const [hd,tx]=e.body[n-3];
    if(tx&&hd.length<=16&&!/^\d\d\.\s/.test(hd)){let bs=210;c.font=bs+'px LAnton';while(c.measureText(hd.toUpperCase()).width>900){bs-=6;c.font=bs+'px LAnton'}c.fillStyle=G;c.fillText(hd.toUpperCase(),90,300+bs*0.8);let y=300+bs*0.8+46;c.fillRect(90,y,80,5);y+=92;c.font='500 52px '+UI;c.fillStyle=WH;wrap(c,tx,900).forEach((l,i)=>c.fillText(l,90,y+i*70))}
    else if(!tx){const m=hd.match(/^(\d\d\.)\s*(.*)$/);c.font='800 40px '+UI;c.fillStyle=G;c.fillText(m[1].replace('.',''),90,360);c.fillRect(90,388,80,5);c.font='800 70px '+UI;c.fillStyle=WH;wrap(c,m[2],900).forEach((l,i)=>c.fillText(l,90,500+i*90))}
    else{c.font='800 62px '+UI;c.fillStyle=G;const L=wrap(c,hd,900);L.forEach((l,i)=>c.fillText(l,90,360+i*78));let y=360+(L.length-1)*78+42;c.fillRect(90,y,80,5);y+=84;c.font='400 46px '+UI;c.fillStyle=WH;wrap(c,tx,900).forEach((l,i)=>c.fillText(l,90,y+i*64))}}
   else if(n===9){c.font='800 76px '+UI;c.fillStyle=G;c.textAlign='center';const L=wrap(c,e.peak,880);const y0=H/2-(L.length*96)/2+60;L.forEach((l,i)=>c.fillText(l,W/2,y0+i*96))}
   else {c.font='800 64px '+UI;c.fillStyle=WH;const L=wrap(c,e.close[0],900);L.forEach((l,i)=>c.fillText(l,90,420+i*82));let y=420+(L.length-1)*82+50;c.fillStyle=G;c.fillRect(90,y,80,5);y+=72;c.font='800 34px '+UI;c.letterSpacing='2px';wrap(c,e.close[1].toUpperCase(),900).forEach((l,i)=>c.fillText(l,90,y+i*48));c.letterSpacing='0px';c.font='400 28px '+UI;c.fillStyle=GR;c.fillText('Education, not financial advice.',90,1190)}
  }
  const name='ndch_ledger_v2_entry_'+e.n+'_'+e.slug+'_'+String(n).padStart(2,'0')+'.png';
  if(window.__PREVIEW){out.push(cv.toDataURL('image/jpeg',0.5))} else {await save(cv,name);out.push(name)}
 }}
window.__OUT=out; return out.length;
})()
