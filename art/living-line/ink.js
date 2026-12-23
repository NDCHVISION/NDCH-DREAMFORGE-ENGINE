// Living Line: gold-leaf engraving drawn in canvas code. Every piece is a pure function of time u in 0..1, so it loops exactly.
const W=1080,H=1920,TAU=Math.PI*2,PI=Math.PI,sin=Math.sin,cos=Math.cos,abs=Math.abs,min=Math.min,max=Math.max,hypot=Math.hypot,atan2=Math.atan2,floor=Math.floor,sqrt=Math.sqrt,exp=Math.exp;
const INK='#0b090a',GOLD=['#2a1606','#6b3d10','#b9812e','#f3d27c','#fff3c4'],CRIM=['#1a0206','#5a0712','#a80f24','#dc143c','#ff6a5a'];
let c;const lerp=(a,b,t)=>a+(b-a)*t,cl=(x,a=0,b=1)=>min(b,max(a,x)),sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
function lg(x0,y0,x1,y1,st){const g=c.createLinearGradient(x0,y0,x1,y1);st.forEach((s,i)=>Array.isArray(s)?g.addColorStop(s[0],s[1]):g.addColorStop(i/(st.length-1),s));return g}
function rg(x,y,r0,r1,st){const g=c.createRadialGradient(x,y,r0,x,y,r1);st.forEach((s,i)=>Array.isArray(s)?g.addColorStop(s[0],s[1]):g.addColorStop(i/(st.length-1),s));return g}
const save=f=>{c.save();f();c.restore()},path=(f,cls)=>{c.beginPath();f();if(cls)c.closePath()};
function poly(P,cls){c.beginPath();P.forEach((p,i)=>i?c.lineTo(p[0],p[1]):c.moveTo(p[0],p[1]));if(cls)c.closePath()}
function curve(P,cls){ // smooth line through points
 c.beginPath();const n=P.length,g=i=>cls?P[(i+n)%n]:P[cl(i,0,n-1)];c.moveTo(P[0][0],P[0][1]);for(let i=0;i<(cls?n:n-1);i++){const a=g(i-1),b=g(i),d=g(i+1),e=g(i+2);c.bezierCurveTo(b[0]+(d[0]-a[0])/6,b[1]+(d[1]-a[1])/6,d[0]-(e[0]-b[0])/6,d[1]-(e[1]-b[1])/6,d[0],d[1])}if(cls)c.closePath()}
function glow(x,y,r,col,a=1){save(()=>{c.globalCompositeOperation='lighter';c.globalAlpha=a;c.fillStyle=rg(x,y,0,r,[[0,col],[.25,col.replace(/[\d.]+\)$/,'.35)')],[.6,col.replace(/[\d.]+\)$/,'.08)')],[1,col.replace(/[\d.]+\)$/,'0)')]]);c.fillRect(x-r,y-r,2*r,2*r)})}
// engraver's shading: lines whose weight follows a tone function, clipped to the current shape
function hatch(clip,box,ang,gap,tone,col,wmax=1){save(()=>{clip();c.clip();c.fillStyle=col;const[x0,y0,x1,y1]=box,cx=(x0+x1)/2,cy=(y0+y1)/2,R=hypot(x1-x0,y1-y0)/2,ca=cos(ang),sa=sin(ang);
 for(let v=-R;v<=R;v+=gap){let up=[],dn=[],on=false;const fl=()=>{if(up.length>1){poly(up.concat(dn.reverse()),true);c.fill()}up=[];dn=[]};for(let u=-R;u<=R+.1;u+=14){const x=cx+u*ca-v*sa,y=cy+u*sa+v*ca,w=cl(tone(x,y))*gap*.5*wmax;if(w>.12){up.push([x-sa*w*-1*-1,y+ca*w*-1]);dn.push([x+sa*w*-1*-1,y+ca*w])}else fl()}fl()}})}
// a rounded, lit limb or tube between two points
function limb(ax,ay,bx,by,w0,w1,pal=GOLD,o={}){const a=atan2(by-ay,bx-ax),L=hypot(bx-ax,by-ay);save(()=>{c.translate(ax,ay);c.rotate(a);const sh=()=>{c.beginPath();c.moveTo(0,-w0);c.quadraticCurveTo(L*.32,-w0*1.18*(o.b||1),L,-w1);c.arc(L,0,w1,-PI/2,PI/2);c.quadraticCurveTo(L*.32,w0*1.18*(o.b||1),0,w0);c.arc(0,0,w0,PI/2,PI*1.5);c.closePath()};
 sh();c.lineWidth=o.ol||5;c.strokeStyle=INK;c.stroke();const s=sin(a)>=0||abs(a)<PI/2?1:1,f=cos(a)>=0?1:-1;c.fillStyle=lg(0,-w0*f,0,w0*f,[[0,pal[2]],[.18,pal[4]],[.36,pal[3]],[.62,pal[2]],[.86,pal[1]],[1,pal[0]]]);c.fill();
 if(o.rings){c.save();sh();c.clip();c.lineWidth=1.6;c.strokeStyle='rgba(20,8,0,.55)';for(let k=1;k<o.rings;k++){const x=L*k/o.rings;c.beginPath();c.ellipse(x,0,w0*.35,w0*1.3,0,-PI/2,PI/2);c.stroke()}c.restore()}})}
function ball(x,y,r,pal=GOLD,ol=4){c.beginPath();c.arc(x,y,r,0,TAU);c.lineWidth=ol;c.strokeStyle=INK;c.stroke();c.fillStyle=rg(x-r*.35,y-r*.4,r*.05,r*1.25,[[0,pal[4]],[.25,pal[3]],[.6,pal[2]],[.85,pal[1]],[1,pal[0]]]);c.fill()}
function tube(P,w,pal=GOLD,cls){curve(P,cls);c.lineCap='round';c.lineJoin='round';c.lineWidth=w+5;c.strokeStyle=INK;c.stroke();c.lineWidth=w;c.strokeStyle=pal[1];c.stroke();c.lineWidth=w*.62;c.strokeStyle=pal[2];c.stroke();c.save();c.translate(-w*.10,-w*.16);c.lineWidth=w*.22;c.strokeStyle=pal[4];c.stroke();c.restore()}
// two-bone reach; side picks which way the joint bends
function ik(hx,hy,fx,fy,a,b,side){let dx=fx-hx,dy=fy-hy,d=min(hypot(dx,dy),(a+b)*.999),t=atan2(dy,dx),k=Math.acos(cl((a*a+d*d-b*b)/(2*a*d),-1,1));return[hx+a*cos(t+side*k),hy+a*sin(t+side*k)]}
// the NDCH mark
const EMBO=(()=>{const zc=3.67,RO=4.33,RI=3.53,A=(r,a,b,n)=>Array.from({length:n},(_,i)=>{const t=a+(b-a)*i/(n-1);return[r*cos(t),zc+r*sin(t)]});const ai=Math.asin((4.86-zc)/RI),aj=Math.asin((5.545-zc)/RI),R=[[.65,0],[.65,2.29],[2.15,4.86],...A(RI,ai,-.015,16)];return[[...R,...A(RO,-.015,PI+.015,90),...R.map(p=>[-p[0],p[1]]).reverse()],[[0,3.26],[1.29,5.545],...A(RI,aj,PI-aj,60),[-1.29,5.545]]]})();
function mark(x,y,h,rot=0){const s=h/8;c.beginPath();for(const L of EMBO){L.forEach((p,i)=>{const X=p[0]*s,Y=-(p[1]-4)*s,q=[x+X*cos(rot)-Y*sin(rot),y+X*sin(rot)+Y*cos(rot)];i?c.lineTo(...q):c.moveTo(...q)});c.closePath()}}
// grain and vignette, drawn once
let _gr;function finish(u){if(!_gr){_gr=[];for(let k=0;k<4;k++){const q=document.createElement('canvas');q.width=540;q.height=960;const x=q.getContext('2d'),d=x.createImageData(540,960),r=rng(k+5);for(let i=0;i<d.data.length;i+=4){const v=r()*255;d.data[i]=v;d.data[i+1]=v*.92;d.data[i+2]=v*.8;d.data[i+3]=22}x.putImageData(d,0,0);_gr.push(q)}}
 save(()=>{c.fillStyle=rg(W/2,H*.44,H*.30,H*.72,['rgba(0,0,0,0)','rgba(0,0,0,.72)']);c.fillRect(0,0,W,H);c.globalCompositeOperation='overlay';c.drawImage(_gr[floor(u*360)%4],0,0,W,H)})}
function caption(L,u,a,b,y=1545,size=104){const al=(a<=0?1:sm(a,a+.018,u))*(1-sm(b-.018,b,u));if(al<=0)return;save(()=>{c.globalAlpha=al;c.font=`700 ${size}px CG`;c.textBaseline='alphabetic';L.forEach((l,i)=>{const T=l.split('*'),w=T.reduce((s,t)=>s+c.measureText(t).width,0);let x=(W-w)/2;const Y=y-(L.length-1-i)*size*1.02;T.forEach((t,k)=>{c.shadowColor='rgba(0,0,0,.95)';c.shadowBlur=26;c.lineWidth=11;c.lineJoin='round';c.strokeStyle='rgba(0,0,0,.95)';c.strokeText(t,x,Y);c.shadowBlur=0;c.fillStyle=k%2?'#e9c46a':'#f5f2eb';c.fillText(t,x,Y);x+=c.measureText(t).width})})})}
