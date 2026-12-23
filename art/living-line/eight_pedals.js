// EIGHT PEDALS: a spider does not shrink to fit a bicycle. It builds one with web wheels, three cranks and handlebars for two.
const DUR=14,CAPS=[[['They built it','for *two* legs.'],0,.24],[['So it built one','for *eight.*'],.30,.62],[['Stop shrinking','to *fit.*'],.68,.965]];
// camera: from u, to u, then x, y, zoom at the start and at the end. Vector drawing, so a close-up is as sharp as the wide.
const CAM=[[0,.215,540,960,1,540,1000,1.07],[.215,.43,330,1180,1.75,620,1190,1.9],[.43,.635,500,850,1.72,700,850,1.95],[.635,.825,540,960,1,540,900,1.05],[.825,.925,790,1230,1.95,640,1210,1.8],[.925,1,540,960,1.04,540,960,1]];
const SKY=[];{const r=rng(4);for(let i=0;i<240;i++)SKY.push([r()*W,r()*980,r()*r()*2.4+.5,r()*6.28,1+floor(r()*3)])}
const city=(seed,n,w0,w1,h0,h1)=>{const r=rng(seed),o=[];for(let i=0;i<n;i++)o.push({x:(i+r()*.7)/n,w:lerp(w0,w1,r()),h:lerp(h0,h1,r()**1.6),k:floor(r()*4),s:r()});return o},C1=city(11,15,70,130,150,420),C2=city(23,9,120,210,260,640);
const ropeY=x=>1392+30*exp(-(((x-540)/430)**2))-(abs(x-540)/540)**2*26;
function tower(x,b,w,h,k,far,s){const top=b-h,col=far?['#1b0c0e','#0d0607']:['#120a0b','#070405'],p=()=>{c.beginPath();c.moveTo(x-w/2,b+400);c.lineTo(x-w/2,top);if(k==0){c.arc(x,top,w/2,PI,0)}else if(k==1){c.lineTo(x-w*.32,top-w*.35);c.lineTo(x,top-w*1.25);c.lineTo(x+w*.32,top-w*.35);c.lineTo(x+w/2,top)}else if(k==2){for(let i=1;i<4;i++){c.lineTo(x-w/2+i*w*.12,top-(i-1)*w*.22);c.lineTo(x-w/2+i*w*.12,top-i*w*.22)}for(let i=3;i>0;i--){c.lineTo(x+w/2-i*w*.12,top-i*w*.22);c.lineTo(x+w/2-i*w*.12,top-(i-1)*w*.22)}c.lineTo(x+w/2,top)}else{c.lineTo(x-w*.5,top-w*.2);c.quadraticCurveTo(x,top-w*.3,x,top-w*1.05);c.quadraticCurveTo(x,top-w*.3,x+w*.5,top-w*.2);c.lineTo(x+w/2,top)}c.lineTo(x+w/2,b+400);c.closePath()};
 p();c.fillStyle=lg(x-w/2,0,x+w/2,0,[col[0],col[1],col[1]]);c.fill();hatch(p,[x-w/2,top-w*1.3,x+w/2,b+60],PI/2,far?9:11,(X,Y)=>((x+w*.15-X)/w)*.55*(far?.7:1),far?'rgba(150,70,34,.55)':'rgba(214,140,58,.62)');
 const r=rng(floor(s*1e6)),nx=max(2,floor(w/26));for(let j=0;j<h/38-1;j++)for(let i=0;i<nx;i++)if(r()<.40){const X=x-w/2+(i+.5)*w/nx,Y=top+26+j*38;c.fillStyle=`rgba(255,${190+r()*40},${96+r()*50},${(far?.35:.8)*(.5+.5*r())})`;c.beginPath();c.moveTo(X-4,Y+13);c.lineTo(X-4,Y);c.arc(X,Y,4,PI,0);c.lineTo(X+4,Y+13);c.fill()}}
function curl(x,y,s,dir,al){ // engraved cloud scroll
 c.save();c.translate(x,y);c.scale(dir*s,s);for(let k=0;k<6;k++){c.beginPath();const R=70-k*11;for(let a=0;a<=1;a+=.05){const t=PI*1.02+a*PI*(1.45),q=R*(1-a*.30);const X=cos(t)*q*1.18,Y=sin(t)*q*.86;a?c.lineTo(X,Y):c.moveTo(X-190+k*9,Y+34-k*3),a==0&&c.quadraticCurveTo(X-60,Y+30,X,Y)}c.lineWidth=(k==0?4.2:2.2);c.strokeStyle=k==0?`rgba(243,210,124,${al})`:`rgba(196,128,52,${al*.75})`;c.stroke()}c.restore()}
function cloud(y,u,sp,s,al,seed,n,nof){const r=rng(seed);for(let i=0;i<n;i++){const span=W+700,x=((i+r()*.6)/n*span-u*sp*span%span+span*2)%span-350,yy=y+(r()-.5)*70,k=s*lerp(.7,1.25,r()),d=r()<.5?1:-1;nof||save(()=>{c.beginPath();c.ellipse(x,yy+40*k,240*k,44*k,0,0,TAU);c.fillStyle=`rgba(24,9,11,${al*.8})`;c.fill()});curl(x,yy,k,d,al);curl(x+120*k,yy+22*k,k*.7,d,al)}}
function wheel(x,y,R,rot){save(()=>{c.translate(x,y);
 c.beginPath();c.arc(0,0,R,0,TAU);c.fillStyle='rgba(8,4,5,.55)';c.fill();
 for(const[r,w,q]of[[R,20,INK],[R,14,'#1d1210'],[R+5,3,GOLD[3]],[R-7,2.4,GOLD[2]]]){c.beginPath();c.arc(0,0,r,0,TAU);c.lineWidth=w;c.strokeStyle=q;c.stroke()}
 c.rotate(rot);const N=16;c.lineCap='round';for(let i=0;i<N;i++){const a=i*TAU/N;c.beginPath();c.moveTo(cos(a)*16,sin(a)*16);c.lineTo(cos(a)*(R-9),sin(a)*(R-9));c.lineWidth=2.6;c.strokeStyle=lg(0,0,cos(a)*R,sin(a)*R,[GOLD[4],GOLD[2]]);c.stroke()}
 for(let j=1;j<9;j++){const r=22+(R-34)*(j/9)**.92;c.beginPath();for(let i=0;i<N;i++){const a=i*TAU/N,b=a+TAU/N,m=(a+b)/2,q=r*.905;i||c.moveTo(cos(a)*r,sin(a)*r);c.quadraticCurveTo(cos(m)*q,sin(m)*q,cos(b)*r,sin(b)*r)}c.lineWidth=1.9;c.strokeStyle=`rgba(248,218,140,${.95-.04*j})`;c.stroke()}
 for(let i=0;i<N;i+=2)for(let j=3;j<9;j+=2){const a=i*TAU/N,r=22+(R-34)*(j/9)**.92;c.fillStyle='#fff6d2';c.beginPath();c.arc(cos(a)*r,sin(a)*r,2.7,0,TAU);c.fill()}
 c.rotate(-rot);ball(0,0,17);c.rotate(rot);c.fillStyle=INK;for(let i=0;i<6;i++){c.beginPath();c.arc(cos(i*TAU/6)*9.5,sin(i*TAU/6)*9.5,2.1,0,TAU);c.fill()}});
 save(()=>{c.beginPath();c.arc(x,y,R,-2.5,-1.1);c.lineWidth=5;c.strokeStyle='rgba(255,244,200,.8)';c.stroke()})}
const BB=[[392,1238],[532,1238],[672,1238]],RW=165,WB=[215,892],CR=54; // cranks, wheels
function sprocket(x,y,r,rot,n){save(()=>{c.translate(x,y);c.rotate(rot);c.beginPath();for(let i=0;i<n*2;i++){const a=i*PI/n,q=i%2?r:r+6;c.lineTo(cos(a-.06)*q,sin(a-.06)*q);c.lineTo(cos(a+.06)*q,sin(a+.06)*q)}c.closePath();for(let i=0;i<5;i++){const a=i*TAU/5;c.moveTo(cos(a)*r*.58+r*.2,sin(a)*r*.58);c.arc(cos(a)*r*.58,sin(a)*r*.58,r*.2,0,TAU,true)}c.lineWidth=4;c.strokeStyle=INK;c.stroke();c.fillStyle=lg(-r,-r,r,r,[GOLD[3],GOLD[2],GOLD[1]]);c.fill('evenodd')});ball(x,y,8)}
function chain(P0,P1,r0,r1,ph){ // runs over both sprockets, links move with the pedals
 const[x0,y0]=P0,[x1,y1]=P1,L=[],a=atan2(y1-y0,x1-x0),d=hypot(x1-x0,y1-y0),q=Math.acos((r0-r1)/d);const A=[[x0+r0*cos(a-q),y0+r0*sin(a-q)],[x1+r1*cos(a-q),y1+r1*sin(a-q)]],B=[[x1+r1*cos(a+q),y1+r1*sin(a+q)],[x0+r0*cos(a+q),y0+r0*sin(a+q)]];for(let i=0;i<=40;i++)L.push([lerp(A[0][0],A[1][0],i/40),lerp(A[0][1],A[1][1],i/40)]);for(let i=1;i<14;i++){const t=a-q+(2*q)*i/14;L.push([x1+r1*cos(t),y1+r1*sin(t)])}for(let i=0;i<=40;i++)L.push([lerp(B[0][0],B[1][0],i/40),lerp(B[0][1],B[1][1],i/40)+sin(i/40*PI)*4]);for(let i=1;i<16;i++){const t=a+q+(TAU-2*q)*i/16;L.push([x0+r0*cos(t),y0+r0*sin(t)])}
 poly(L,true);c.lineWidth=8;c.strokeStyle=INK;c.stroke();c.setLineDash([9,6]);c.lineDashOffset=-ph;c.lineWidth=5.2;c.strokeStyle=GOLD[2];c.stroke();c.setLineDash([3,12]);c.lineDashOffset=-ph-3;c.lineWidth=2.6;c.strokeStyle=GOLD[4];c.stroke();c.setLineDash([])}
function crank(i,far,th){const a=th+i*TAU/3+(far?PI:0),[x,y]=BB[i],px=x+CR*cos(a),py=y+CR*sin(a);return[x,y,px,py]}
function frameBike(){const T=(P,w)=>tube(P,w,['#050304','#1a1211','#3a2622','#a8763a','#ffe9b0']);const[r,f]=[[WB[0],1238],[WB[1],1238]];
 T([r,BB[0]],13);T([BB[0],BB[1]],17);T([BB[1],BB[2]],17);T([r,[352,1062]],12);T([[352,1062],BB[0]],15);T([[352,1062],[770,1052]],16);T([BB[2],[770,1060]],17);T([BB[1],[560,1056]],13);T([[782,1010],[806,1110],[838,1180],f],15);T([[774,968],[790,1040]],19);
 for(const p of [[352,1062],[770,1054],[560,1057],BB[0],BB[1],BB[2]])ball(p[0],p[1],11);
 T([[352,1062],[338,984]],11);save(()=>{curve([[276,972],[312,960],[368,968],[408,976],[368,988],[308,992]],true);c.lineWidth=5;c.strokeStyle=INK;c.stroke();c.fillStyle=lg(290,958,300,992,CRIM.slice(1,4).reverse());c.fill()});
 T([[774,968],[768,926],[800,902],[846,910],[858,946],[832,962]],12);
 save(()=>{const g=[896,1000];ball(g[0]-26,g[1]+4,19);glow(g[0],g[1]+4,210,'rgba(255,196,96,.75)',.85);c.fillStyle='#fff6d6';c.beginPath();c.ellipse(g[0]-10,g[1]+4,7,16,0,0,TAU);c.fill()});T([[806,990],[866,1002]],8)}
function draw(u){const th=u*TAU*9,wr=u*TAU*(9*32/24/1),wrot=u*TAU*(2*6);const bob=3.2*sin(th*2+.4),sc=u; // integer turns: the loop closes
 c.fillStyle=lg(0,0,0,H,[[0,'#050304'],[.28,'#17070b'],[.50,'#4a0c14'],[.64,'#8f2a16'],[.70,'#b4571f'],[.76,'#2a0c0d'],[1,'#050303']]);c.fillRect(0,0,W,H);
 for(const[x,y,s,p,k]of SKY){const a=(.35+.65*abs(sin(p+u*TAU*k)))*(1-y/1000);c.fillStyle=`rgba(255,226,170,${a})`;c.fillRect(x-s/2,y-s/2,s,s)}
 // the disc and the rings of sound around it
 const J0=.655,J1=.80,jq=cl((u-J0)/(J1-J0)),air=4*jq*(1-jq),sp=sm(0,.35,jq)*(1-sm(.62,1,jq)),land=u>J1?exp(-(u-J1)*34):0,dip=60*land*cos((u-J1)*150)+44*(sm(.60,J0,u)-sm(J0,J0+.02,u))*1; // the leap: rope loads, all eight legs let go, rope catches
 const sx=560,sy=770,R=372;glow(sx,sy,900,'rgba(230,90,40,.55)',.8);
 for(let k=0;k<9;k++){const q=((k+u*3)%9)/9,r=R+34+q*560;c.beginPath();c.arc(sx,sy,r,0,TAU);c.lineWidth=lerp(7,1.2,q);c.strokeStyle=`rgba(243,196,104,${.62*(1-q)**1.3*sm(0,.06,q)})`;c.stroke()}
 const disc=()=>{c.beginPath();c.arc(sx,sy,R,0,TAU)};disc();c.fillStyle=rg(sx-90,sy-120,20,R*1.5,['#ffe7a4','#e9a94a','#a5521f','#4a130f']);c.fill();
 hatch(disc,[sx-R,sy-R,sx+R,sy+R],-.12,9,(x,y)=>{const d=hypot(x-sx,y-sy)/R,l=((x-sx)*.45+(y-sy)*.75)/R;return cl(.12+.55*l+.35*d*d+.13*sin(x*.013+y*.021)*sin(y*.017-x*.006))},'rgba(60,12,8,.80)');
 save(()=>{disc();c.clip();for(const[x,y,r]of[[-150,-120,64],[90,-210,40],[190,-30,86],[-60,110,52],[-230,40,34],[60,210,70]]){c.beginPath();c.arc(sx+x,sy+y,r,0,TAU);c.lineWidth=2;c.strokeStyle='rgba(90,24,10,.55)';c.stroke();c.beginPath();c.arc(sx+x+r*.12,sy+y+r*.12,r*.86,.2,2.6);c.lineWidth=5;c.strokeStyle='rgba(74,16,8,.45)';c.stroke()}});disc();c.lineWidth=5;c.strokeStyle='#ffe9ae';c.stroke();
 cloud(560,u,1,.8,.75,3,4,1);
 const span=1500;for(const t of C1){const x=((t.x*span-u*span)%span+span)%span-210;tower(x,1500,t.w,t.h,t.k,true,t.s)}
 cloud(1190,u,1,1.0,.55,8,5);
 save(()=>{c.fillStyle=lg(0,1080,0,1500,['rgba(150,50,24,0)','rgba(150,52,24,.55)']);c.fillRect(0,1080,W,420)});
 const s2=1700;for(const t of C2){const x=((t.x*s2-u*2*s2)%s2+s2)%s2-300;tower(x,1720,t.w,t.h*.86,t.k,false,t.s)}
 cloud(1500,u,2,1.25,.80,15,5);
 // the thread
 const rp=[];for(let x=-20;x<=1100;x+=20)rp.push([x,ropeY(x)+2.2*sin(x*.03-u*TAU*12)*sin(cl((x+20)/1120)*PI)+bob*.4+dip*sin(cl((x+20)/1120)*PI)]);poly(rp);c.lineWidth=13;c.strokeStyle=INK;c.stroke();c.lineWidth=8;c.strokeStyle=GOLD[2];c.stroke();c.lineWidth=2.6;c.strokeStyle=GOLD[4];c.stroke();
 for(let k=0;k<44;k++){const x=((k*27-u*12*27*4)%1188+1188)%1188-40,y=ropeY(x)+bob*.4+dip*sin(cl((x+20)/1120)*PI);c.beginPath();c.moveTo(x-5,y+5);c.lineTo(x+5,y-5);c.lineWidth=2.4;c.strokeStyle='rgba(60,26,6,.9)';c.stroke()}
 for(let k=0;k<6;k++){const x=((k*216-u*48*27)%1296+1296)%1296-108,y=ropeY(x)+bob*.4+dip*sin(cl((x+20)/1120)*PI),sw=.16*sin(u*TAU*5+k*1.9);save(()=>{c.translate(x,y);c.rotate(sw);c.beginPath();c.moveTo(0,3);c.lineTo(0,46);c.lineWidth=2.6;c.strokeStyle=GOLD[2];c.stroke();c.beginPath();c.moveTo(-15,50);c.quadraticCurveTo(-21,76,-10,96);c.lineTo(10,96);c.quadraticCurveTo(21,76,15,50);c.closePath();c.fillStyle=rg(0,76,2,30,['#fff4c8','#f7a93c','#a32414']);c.fill();c.lineWidth=2.4;c.strokeStyle=INK;c.stroke();for(const X of[-8,0,8]){c.beginPath();c.moveTo(X*.8,51);c.quadraticCurveTo(X*1.4,75,X*.6,95);c.lineWidth=1.5;c.strokeStyle='rgba(70,14,6,.7)';c.stroke()}ball(0,48,6,GOLD,2);ball(0,99,5,GOLD,2)});glow(x,y+76,120,'rgba(255,140,50,.6)',.6)}
 save(()=>{c.translate(540,1400+bob+2-air*235+dip*.92);c.rotate(-.13*sin(jq*PI)*(1-jq*.7));c.scale(.94,.94);c.translate(-540,-1400);
 const hip=i=>[470+i*62,880+abs(i-1.4)*6];const legTo=(i,fx,fy,far,s)=>{const h=hip(i),A=far?[-2.45,-1.62,-.95,-.30]:[2.62,1.86,1.02,.10],an=A[min(3,floor(i))],k0=sp;fx=lerp(fx,h[0]+396*cos(an),k0);fy=lerp(fy,h[1]+396*sin(an),k0);const k=ik(h[0],h[1],fx,fy-12,205,218,s),p=far?['#0d0506','#2a1210','#54271a','#86452a','#b8693c']:GOLD;limb(h[0],h[1],k[0],k[1],17,12,p,{rings:7});limb(k[0],k[1],fx,fy-10,12,6.5,p,{rings:9});ball(k[0],k[1],14.5,far?p:['#000','#0c0809','#2a1a16','#8a5a2c','#fff0c4']);limb(fx-7,fy-8,fx+17,fy-3,6,4,p)};
 const far=[0,1,2].map(i=>crank(i,true,th));
 wheel(WB[0],1238,RW,wrot);wheel(WB[1],1238,RW,wrot);
 far.forEach(q=>{limb(q[0],q[1],q[2],q[3],6,5,['#0a0503','#3d220b','#7a4d1c','#b98338','#dcae62'])});[0,1,2].forEach(i=>legTo(i+.35,far[i][2],far[i][3],true,i<1?-1:i<2?-1:-1));legTo(3.2,838,928,true,-1);
 frameBike();chain([BB[0][0],1238],[WB[0],1238],40,24,u*DASH*9);chain([BB[2][0],1238],[BB[0][0],1238],34,34,u*DASH*9);BB.forEach((b,i)=>sprocket(b[0],b[1],36,th,18));sprocket(WB[0],1238,20,wrot,11);
 // body
 const ab=()=>{c.beginPath();c.moveTo(498,868);c.bezierCurveTo(470,742,330,676,226,724);c.bezierCurveTo(128,770,118,884,196,938);c.bezierCurveTo(300,1004,470,974,498,868);c.closePath()};
 ab();c.lineWidth=8;c.strokeStyle=INK;c.stroke();c.fillStyle=rg(286,770,10,270,['#fff3c4','#f0c665','#bf8430','#6b3a10','#2a1406']);c.fill();
 save(()=>{ab();c.clip();for(let k=0;k<11;k++){const x=150+k*36;c.beginPath();c.ellipse(x-60,850,96,190,-.28,-1.35,1.35);c.lineWidth=3.2;c.strokeStyle='rgba(48,20,2,.72)';c.stroke();c.beginPath();c.ellipse(x-56,850,96,190,-.28,-1.35,1.35);c.lineWidth=1.5;c.strokeStyle='rgba(255,240,180,.6)';c.stroke()}});
 hatch(ab,[110,680,510,990],.5,8,(x,y)=>cl(((y-800)/170-(300-x)/900)*.9),'rgba(40,14,2,.75)');save(()=>{c.beginPath();c.arc(300,838,72,0,TAU);c.fillStyle='rgba(14,7,5,.92)';c.fill();c.lineWidth=5;c.strokeStyle=GOLD[3];c.stroke();c.beginPath();c.arc(300,838,62,0,TAU);c.lineWidth=1.8;c.strokeStyle=GOLD[2];c.stroke();mark(300,840,82,-.10);c.fillStyle=lg(262,800,340,880,[GOLD[4],GOLD[3],GOLD[2]]);c.fill('evenodd')});
 const near=[0,1,2].map(i=>crank(i,false,th));near.forEach(q=>{limb(q[0],q[1],q[2],q[3],7,5.5);limb(q[2]-19,q[3],q[2]+19,q[3],5,5,['#000','#160d0c','#3a2420','#9b6a34','#ffe9b0']);ball(q[2],q[3],6)});
 ball(505,866,24,['#000','#0c0809','#2a1a16','#8a5a2c','#fff0c4']);
 const th_=()=>{c.beginPath();c.ellipse(576,862,92,62,-.06,0,TAU)};th_();c.lineWidth=8;c.strokeStyle=INK;c.stroke();c.fillStyle=rg(552,828,6,120,['#fff3c4','#efc260','#b47a2a','#5c3110','#2a1406']);c.fill();hatch(th_,[480,796,672,928],-.5,7.5,(x,y)=>cl((y-852)/70*.8),'rgba(40,14,2,.75)');
 [0,1,2].forEach(i=>legTo(i,near[i][2],near[i][3],false,-1));legTo(3,846,912,false,-1);
 // scarf
 const sf=[];for(let i=0;i<=22;i++){const q=i/22;sf.push([628-q*760,812-168*(1-exp(-q*5.2))-q*70+sin(q*7.5-u*TAU*11)*40*q**.8+sin(q*15-u*TAU*17)*10*q])}const lo=sf.map((p,i)=>[p[0]+4,p[1]+lerp(30,78,(i/22)**.8)+sin(i*.9-u*TAU*13)*7*(i/22)]);const sc_=()=>{poly(sf.concat(lo.slice().reverse()),true)};sc_();c.lineWidth=6;c.strokeStyle=INK;c.stroke();c.fillStyle=lg(600,0,0,0,[CRIM[2],CRIM[3],CRIM[2],CRIM[1]]);c.fill();for(let k=1;k<6;k++){poly(sf.map((p,i)=>[p[0],lerp(p[1],lo[i][1],k/6+.05*sin(i*.7-u*TAU*13+k))]));c.lineWidth=k%2?3:1.6;c.strokeStyle=k%2?'rgba(40,0,6,.5)':'rgba(255,140,110,.55)';c.stroke()}
 save(()=>{const hd=()=>{c.beginPath();c.ellipse(680,836,54,46,.12,0,TAU)};hd();c.lineWidth=8;c.strokeStyle=INK;c.stroke();c.fillStyle=rg(664,812,4,78,['#fff6d2','#f3cb6c','#b9812e','#5c3110']);c.fill();hatch(hd,[620,786,740,886],-.5,6.5,(x,y)=>cl((y-834)/46*.8),'rgba(40,14,2,.7)');
  for(const[x,y,r]of[[704,822,15],[678,808,11],[718,848,9],[694,846,8],[654,812,7]]){c.beginPath();c.arc(x,y,r,0,TAU);c.fillStyle='#080506';c.fill();c.lineWidth=2.4;c.strokeStyle=GOLD[1];c.stroke();c.fillStyle='#fff';c.beginPath();c.arc(x+r*.25,y-r*.35,r*.26,0,TAU);c.fill();c.beginPath();c.arc(x,y,r*.7,.4,1.9);c.lineWidth=1.8;c.strokeStyle='rgba(220,60,40,.9)';c.stroke()}
  for(const k of[0,1]){c.beginPath();c.moveTo(706+k*14,872-k*6);c.quadraticCurveTo(738+k*10,892,722+k*12,918);c.quadraticCurveTo(720+k*10,892,694+k*14,878-k*6);c.closePath();c.fillStyle='#0b0708';c.fill();c.lineWidth=2;c.strokeStyle=GOLD[2];c.stroke()}
  c.beginPath();c.moveTo(674,794);c.lineTo(716,806);c.lineWidth=7;c.strokeStyle=INK;c.stroke();c.lineWidth=3;c.strokeStyle=GOLD[2];c.stroke()}); // a set brow
 save(()=>{curve([[600,806],[640,796],[662,822],[668,868],[652,916],[620,926],[618,880],[604,840]],true);c.lineWidth=6;c.strokeStyle=INK;c.stroke();c.fillStyle=lg(600,806,650,910,[CRIM[3],CRIM[2],CRIM[1]]);c.fill()})
 });
 // light off the lamp, dust in the slipstream
 save(()=>{c.globalCompositeOperation='lighter';c.beginPath();c.moveTo(900,1000+bob);c.lineTo(1200,900);c.lineTo(1200,1330);c.closePath();c.fillStyle=lg(900,0,1140,0,['rgba(255,200,110,.34)','rgba(255,170,70,0)']);c.fill()});
 const r=rng(77);save(()=>{c.globalCompositeOperation='lighter';for(let i=0;i<170;i++){const sp=2+floor(r()*4),x=((r()-u*sp)%1+1)%1*1200-60,y=560+r()*1050+18*sin(u*TAU*2+i),s=r();c.strokeStyle=`rgba(255,${170+s*60},${80+s*70},${.15+.6*s*s})`;c.lineWidth=1+2.4*s;c.beginPath();c.moveTo(x,y);c.lineTo(x+10+26*s*sp/3,y-1);c.stroke()}});
 cloud(1770,u,3,1.9,.85,29,5);
 for(const[,a,b]of CAPS){const k=(a<=0?1:sm(a-.01,a+.02,u))*(1-sm(b-.02,b,u));if(k>0)save(()=>{c.setTransform(1,0,0,1,0,0);c.globalAlpha=k*.62;c.translate(540,1560);c.scale(1,.34);c.fillStyle=rg(0,0,40,520,['rgba(4,1,2,1)','rgba(4,1,2,.8)','rgba(4,1,2,0)']);c.fillRect(-540,-540,1080,1080)})}}
const DASH=15*15; // chain travel per crank turn: 15 whole links, so the chain loops too
