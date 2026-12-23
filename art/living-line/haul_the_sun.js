// HAUL THE SUN: a black ox in a gold yoke drags the morning over the ridge.
const DUR=14,CAPS=[[['Nobody hands you','a *morning.*'],0,.27],[['You put your neck','in the *yoke.*'],.33,.62],[['And you','*haul* it up.'],.68,.965]];
const SL=-.17,STEP=9,ST=[];{const r=rng(12);for(let i=0;i<420;i++)ST.push([r()*W,r()*1150,r()*r()*2.6+.5,r()*6.28,1+floor(r()*3)])}
const ground=(x)=>1385+(x-540)*Math.tan(SL);
const rough=(x,u,k)=>5*sin((x+u*k)*TAU/1080*7)+3*sin((x+u*k)*TAU/1080*17+1)+2*sin((x+u*k)*TAU/1080*31+2);
const OXP=['#000','#0b0809','#1c1413','#4a2f22','#d9a15c'];
function sunDisc(x,y,R,u){const rot=u*TAU/4;
 glow(x,y,R*2.5,'rgba(255,150,50,.85)',1);glow(x,y,R*1.5,'rgba(255,210,120,.55)',1);
 // rays: arches of the mark, turning
 save(()=>{c.translate(x,y);c.rotate(rot);for(let i=0;i<32;i++){save(()=>{c.rotate(i*TAU/32);const l=i%2?R*.20:R*.36,w=i%2?.030:.042;c.beginPath();c.moveTo(R*1.045*cos(-w),R*1.045*sin(-w));c.quadraticCurveTo(R*1.045+l*.6,-R*w*.2,R*1.045+l,0);c.quadraticCurveTo(R*1.045+l*.6,R*w*.2,R*1.045*cos(w),R*1.045*sin(w));c.closePath();c.lineWidth=4;c.strokeStyle='#3a1206';c.stroke();c.fillStyle=lg(R,0,R*1.045+l,0,['#fff3c4','#f3b849','#c0531b']);c.fill()})}});
 const d=()=>{c.beginPath();c.arc(x,y,R,0,TAU)};d();c.lineWidth=16;c.strokeStyle='#3a1206';c.stroke();c.fillStyle=rg(x+R*.25,y-R*.2,R*.05,R*1.35,['#fffbe4','#ffe39a','#f7a834','#d4551a','#8a1f10']);c.fill();
 save(()=>{d();c.clip();c.translate(x,y);c.rotate(rot);const N=8;for(let k=0;k<5;k++){const r=R*(.94-k*.155);c.beginPath();c.arc(0,0,r,0,TAU);c.lineWidth=k%2?2.4:6;c.strokeStyle='rgba(120,36,8,.72)';c.stroke();const n=[64,48,24,16,12][k];for(let i=0;i<n;i++){const a=i*TAU/n+(k%2)*PI/n;save(()=>{c.rotate(a);if(k==0){c.fillStyle='rgba(120,36,8,.7)';c.fillRect(r-R*.055,-2,R*.05,4)}else if(k==1){c.beginPath();c.arc(r-R*.075,0,R*.036,0,TAU);c.lineWidth=3;c.strokeStyle='rgba(120,36,8,.75)';c.stroke()}else if(k==2){c.beginPath();c.moveTo(r-6,-R*.05);c.lineTo(r-R*.13,0);c.lineTo(r-6,R*.05);c.closePath();c.fillStyle='rgba(120,36,8,.6)';c.fill()}else{c.beginPath();c.arc(r-R*.07,0,R*.05,-PI/2,PI/2);c.lineWidth=3;c.strokeStyle='rgba(120,36,8,.7)';c.stroke()}})}}});
 save(()=>{c.beginPath();c.arc(x,y,R*.27,0,TAU);c.fillStyle=rg(x,y,4,R*.3,['#fffdf0','#ffe9a8','#f5b445']);c.fill();c.lineWidth=5;c.strokeStyle='rgba(120,36,8,.85)';c.stroke();mark(x,y+4,R*.36);c.fillStyle='#7a2208';c.fill('evenodd')});
 hatch(d,[x-R,y-R,x+R,y+R],.9,9,(X,Y)=>cl((hypot(X-x-R*.2,Y-y+R*.2)/R-.62)*1.0),'rgba(96,20,8,.62)');d();c.lineWidth=5;c.strokeStyle='#fff3c4';c.stroke()}
function chainLink(P,ph){ // forged links along a path
 const D=[0];for(let i=1;i<P.length;i++)D.push(D[i-1]+hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]));const L=D[D.length-1],at=s=>{let i=1;while(i<D.length-1&&D[i]<s)i++;const t=(s-D[i-1])/(D[i]-D[i-1]);return[lerp(P[i-1][0],P[i][0],t),lerp(P[i-1][1],P[i][1],t),atan2(P[i][1]-P[i-1][1],P[i][0]-P[i-1][0])]};const n=floor(L/30);for(let i=0;i<=n;i++){const[x,y,a]=at(i*L/n);save(()=>{c.translate(x,y);c.rotate(a);if(i%2){c.beginPath();c.ellipse(0,0,21,11.5,0,0,TAU);c.lineWidth=12;c.strokeStyle=INK;c.stroke();c.lineWidth=7;c.strokeStyle=lg(0,-14,0,14,[GOLD[4],GOLD[2],GOLD[1]]);c.stroke()}else{c.lineCap='round';c.beginPath();c.moveTo(-17,0);c.lineTo(17,0);c.lineWidth=13;c.strokeStyle=INK;c.stroke();c.lineWidth=8;c.strokeStyle=lg(0,-5,0,5,[GOLD[4],GOLD[2],GOLD[0]]);c.stroke()}})}}
const GY=318,STR=212;
function foot(p){p=((p%1)+1)%1;const duty=.64;if(p<duty)return[STR*(.5-p/duty),GY,0];const q=(p-duty)/(1-duty),e=q*q*(3-2*q);return[STR*(-.5+e),GY-58*sin(PI*q)**.9,sin(PI*q)*.7*(1-q*.6)]}
function leg(hx,hy,p,hind,far){ // one skin over the bones: shoulder or thigh, joint, cannon, fetlock
 const f=foot(p),fx=hx+f[0]+(hind?-22:16),fy=f[1],lift=f[2],fet=[fx-6-lift*26,fy-44+lift*4];let J;
 if(hind){const hk=[fet[0]-20-lift*22,fet[1]-88+lift*20],st=ik(hx,hy,hk[0],hk[1],128,120,-1);J=[[hx-26,hy-122,4],[hx-20,hy-96,44],[hx-8,hy-52,80],[hx+4,hy,84],[(hx+st[0])/2+4,(hy+st[1])/2,70],[st[0],st[1],50],[(st[0]+hk[0])/2,(st[1]+hk[1])/2,34],[hk[0]-3,hk[1],22],[(hk[0]+fet[0])/2,(hk[1]+fet[1])/2,15.5],[fet[0],fet[1],18],[fx,fy-16,16]]}
 else{const el=[hx-14+f[0]*.10,hy+62],kn=ik(el[0],el[1],fet[0],fet[1],96,82,-1);J=[[hx+16,hy-116,4],[hx+13,hy-92,36],[hx+7,hy-52,60],[hx,hy,62],[el[0]+2,el[1]-6,48],[(el[0]+kn[0])/2+2,(el[1]+kn[1])/2,31],[kn[0]+2,kn[1],22],[(kn[0]+fet[0])/2,(kn[1]+fet[1])/2,14.5],[fet[0],fet[1],17.5],[fx,fy-16,16]]}
 const S=[],n=J.length;for(let i=0;i<n-1;i++){const g=k=>J[cl(k,0,n-1)],a=g(i-1),b=g(i),d=g(i+1),e=g(i+2);for(let q=0;q<8;q++){const t=q/8,h=k=>.5*(2*b[k]+(d[k]-a[k])*t+(2*a[k]-5*b[k]+4*d[k]-e[k])*t*t+(3*b[k]-a[k]-3*d[k]+e[k])*t**3);S.push([h(0),h(1),h(2)])}}S.push(J[n-1]);
 const N=S.map((q,i)=>{const a=S[max(i-1,0)],b=S[min(i+1,S.length-1)],l=hypot(b[0]-a[0],b[1]-a[1])||1;return[-(b[1]-a[1])/l,(b[0]-a[0])/l]}),A=S.map((q,i)=>[q[0]+N[i][0]*q[2],q[1]+N[i][1]*q[2]]),B=S.map((q,i)=>[q[0]-N[i][0]*q[2],q[1]-N[i][1]*q[2]]),sk=()=>poly(A.concat(B.slice().reverse()),true);
 save(()=>{c.beginPath();c.rect(-600,far?-300:(hind?92:112),1200,900);c.clip();sk();c.lineWidth=far?9:10;c.lineJoin='round';c.strokeStyle=INK;c.stroke()});
 sk();c.fillStyle=far?'#0a0607':lg(hx-90,0,hx+90,0,['#2e1a13','#170e0d','#090606']);c.fill();
 if(!far){hatch(sk,[hx-170,hy-110,hx+190,fy],.35,7.5,(x,y)=>{let m=1e9,v=0;for(let i=0;i<S.length;i+=2){const q=S[i],d=hypot(x-q[0],y-q[1]);if(d<m){m=d;v=((x-q[0])*N[i][0]+(y-q[1])*N[i][1])/q[2]}}const top=sm(hy-130,hy-30,y);return cl(1.15*exp(-(((v-.72)/.36)**2)))*top+cl(.5*exp(-(((v+.15)/.3)**2)))*top*.45},'rgba(255,196,110,.95)',1.1);
  c.lineCap='round';poly(A.slice(hind?32:30));c.lineWidth=2.2;c.strokeStyle='rgba(255,206,130,.8)';c.stroke()}
 else hatch(sk,[hx-170,hy-110,hx+190,fy],.35,9,(x,y)=>.22*sm(hy,hy+100,y),'rgba(220,130,64,.7)');
 save(()=>{c.translate(fx,fy-20);c.rotate(lift*.9);c.beginPath();c.moveTo(-19,-8);c.lineTo(17,-10);c.lineTo(35,20);c.lineTo(-25,20);c.closePath();c.lineWidth=6;c.strokeStyle=INK;c.stroke();c.fillStyle=far?lg(0,-8,0,20,[GOLD[2],GOLD[1],GOLD[0]]):lg(-10,-8,20,20,[GOLD[4],GOLD[3],GOLD[2],GOLD[1]]);c.fill();c.beginPath();c.moveTo(8,-4);c.lineTo(12,19);c.lineWidth=2.4;c.strokeStyle=INK;c.stroke();c.beginPath();c.moveTo(-21,-9);c.quadraticCurveTo(0,2,20,-11);c.lineWidth=5;c.strokeStyle='#0b0708';c.stroke()});return[fx,fy,f]}
function draw(u){const w=u*STEP,bob=5*sin(w*TAU*2+.6),pull=6*sin(w*TAU*2+2.2),nd=.045*sin(w*TAU*2+1.2);
 c.fillStyle=lg(-60,1250,1120,260,[[0,'#ffcf7a'],[.16,'#f08a35'],[.34,'#a62d1c'],[.55,'#3d0e1a'],[.78,'#110812'],[1,'#050409']]);c.fillRect(0,0,W,H);
 for(const[x,y,s,p,k]of ST){const n=cl((x-330)/600+(700-y)/1400);if(n<=.05)continue;c.fillStyle=`rgba(255,236,200,${n*(.35+.65*abs(sin(p+u*TAU*k)))})`;c.fillRect(x-s/2,y-s/2,s*1.2,s*1.2)}
 // night being pushed back, engraved
 hatch(()=>{c.beginPath();c.rect(0,0,W,1400)},[0,0,W,1400],SL,13,(x,y)=>cl((x-260)/1500+(500-y)/2600)*.36,'rgba(120,110,170,.35)');
 const R=372,sx=212,sy=770+bob*.35;
 for(let k=0;k<9;k++){const q=((k+u*4)%9)/9;c.beginPath();c.arc(sx,sy,R*1.42+q*900,0,TAU);c.lineWidth=lerp(8,1.2,q);c.strokeStyle=`rgba(255,206,120,${.55*(1-q)**1.3*sm(0,.08,q)})`;c.stroke()}
 // ranges
 for(let L=0;L<3;L++){const sp=1080,P=[];for(let x=-20;x<=W+20;x+=10){const X=x+u*sp*(L+1);let y=0;for(const[n,a]of[[2,70],[5,34],[9,16],[17,8],[31,4]])y+=abs(sin(X/sp*PI*n+L*2.1))*a;P.push([x,ground(x)-60+L*34-y*(1.5-.32*L)])}poly([[-20,H],...P,[W+20,H]],true);c.fillStyle=lg(0,0,W,0,[['#a8401f','#451320','#160a14'],['#7a2415','#2f0c14','#0f070d'],['#4e150e','#1f090d','#0a0508']][L]);c.fill();poly(P);c.lineWidth=2.4;c.strokeStyle=`rgba(255,190,100,${.35+.15*L})`;c.stroke();hatch(()=>poly([[-20,H],...P,[W+20,H]],true),[0,900,W,1460],1.15,12,(x,y)=>.32*cl((900-x)/900),'rgba(255,170,84,.35)')}
 sunDisc(sx,sy,R,u);
 // fire where it drags along the ridge
 const r=rng(9);
 // ridge
 const G=[];for(let x=-20;x<=W+20;x+=8)G.push([x,ground(x)+rough(x,u,1080)]);poly([[-20,H+5],...G,[W+20,H+5]],true);c.fillStyle=lg(0,1300,300,H,[[0,'#3a120a'],[.18,'#1c0907'],[.6,'#0b0506'],[1,'#040203']]);c.fill();
 save(()=>{poly([[-20,H+5],...G,[W+20,H+5]],true);c.clip();for(let k=1;k<24;k++){const y0=k*(12+k*1.15),P=[];for(let x=-20;x<=W+20;x+=14){const X=x+u*1080*1;P.push([x,ground(x)+y0+rough(x,u,1080)*(1+k*.10)+(4+k*.5)*sin(X*TAU/1080*(5+k%4)+k*1.7)])}poly(P);c.lineWidth=1.6+k*.09;const pd=116+k*14;c.setLineDash([60+k*9,14+k*2,24+k*3,18]);c.lineDashOffset=u*pd*Math.round(1080/pd)+k*70;c.strokeStyle=`rgba(${lerp(255,190,k/24)},${lerp(180,110,k/24)},${lerp(90,50,k/24)},${.62*(1-k/26)})`;c.stroke()}c.setLineDash([]);
  glow(sx+90,ground(sx)+20,560,'rgba(255,120,30,.75)',.9)});
 poly(G);c.lineWidth=10;c.strokeStyle=INK;c.stroke();c.lineWidth=4.5;c.strokeStyle=lg(0,0,W,0,['#fff0b8','#f3b34a','#7a4218']);c.stroke();
 for(let k=0;k<14;k++){const x=((k*108-u*1080)%1512+1512)%1512-200,y=ground(x)+rough(x,u,1080);save(()=>{c.translate(x,y);for(let j=-3;j<4;j++){c.beginPath();c.moveTo(j*4,4);c.quadraticCurveTo(j*7-6,-16,j*10-16-6*sin(u*TAU*9+k),-30+abs(j)*5);c.lineWidth=2.4;c.strokeStyle=j<0?'#d99a45':'#2a120b';c.stroke()}})}
 // the ox
 const ox=[600,ground(600)-GY*.985+4];save(()=>{c.translate(ox[0],ox[1]);c.rotate(SL);c.scale(.985,.985);
 const B=y=>y+bob;leg(-172,B(14),w+.5+.12,true,true);leg(132,B(30),w+.75+.12,false,true);
 // tail
 const tl=[];for(let i=0;i<=14;i++){const q=i/14;tl.push([-262-26*sin(q*2.4)-q*20+sin(q*3-w*TAU)*26*q,B(-70)+q*232])}tube(tl,13,OXP);save(()=>{const e=tl[14],d=tl[13];c.translate(e[0],e[1]);c.rotate(atan2(e[1]-d[1],e[0]-d[0])-PI/2);for(let j=-4;j<5;j++){c.beginPath();c.moveTo(j*1.5,-8);c.quadraticCurveTo(j*6,26,j*4-6,62);c.lineWidth=5;c.strokeStyle=j%2?'#0b0809':'#5a3826';c.stroke()}});
 const body=()=>curve([[-262,B(-62)],[-236,B(-108)],[-150,B(-128)],[-46,B(-122)],[40,B(-150)],[104,B(-196)],[158,B(-192)],[208,B(-150)],[250,B(-104)],[262,B(-40)],[232,B(28)],[204,B(92)],[168,B(138)],[112,B(142)],[30,B(130)],[-80,B(116)],[-168,B(96)],[-236,B(84)],[-276,B(10)]],true);
 body();c.lineWidth=11;c.strokeStyle=INK;c.stroke();c.fillStyle=lg(-270,-60,240,150,['#5a2c18','#2b1711','#140c0c','#070506']);c.fill();
 // engraved muscle: rim of sunlight from behind, then form lines
 hatch(body,[-290,-210,280,160],.35,7.5,(x,y)=>cl(1.15*exp(-(((x+262)/95)**2))+.95*exp(-(((y-bob+150-(x>20?52*exp(-(((x-125)/85)**2)):0))/34)**2))),'rgba(255,196,110,.95)',1.1);
 const M=(x,y,rx,ry,a,s)=>hatch(()=>{body()},[x-rx,y-ry,x+rx,y+ry],a,8,(X,Y)=>{const p=hypot((X-x)/rx,(Y-y)/ry);return p>1?0:s*(1-p)*cl(.55-((X-x)/rx*.6+(Y-y)/ry*.8))},'rgba(236,160,84,.85)');
 M(-190,B(0),110,120,.9,1.0);M(120,B(-60),110,130,-.5,1.0);M(150,B(70),80,80,.7,.8);M(-50,B(-10),120,100,.1,.62);M(10,B(70),130,60,.05,.5);
 save(()=>{body();c.clip();c.lineCap='round';for(const P of[[[-120,-120],[-138,-40],[-112,50],[-150,110]],[[40,-140],[36,-50],[66,30],[52,120]],[[190,-150],[150,-70],[182,20],[160,120]],[[-40,60],[10,84],[60,72]],[[-90,-30],[-60,-10],[-30,-16]],[[-86,2],[-56,20],[-26,14]],[[-80,34],[-50,50],[-20,44]]]){curve(P.map(p=>[p[0],B(p[1])]));c.lineWidth=5;c.strokeStyle='rgba(0,0,0,.65)';c.stroke();c.save();c.translate(-3,-1);c.lineWidth=1.8;c.strokeStyle='rgba(255,190,104,.7)';c.stroke();c.restore()}});
 leg(-190,B(6),w+.12,true,false);leg(116,B(22),w+.25+.12,false,false);
 // chain, from the yoke back to the sun
 save(()=>{c.rotate(-SL);const e=[(sx-ox[0])/.985+R*.985*cos(.16),(sy-ox[1])/.985+R*.985*sin(.16)],a=SL,s=[(96)*cos(a)-(B(-172))*sin(a),(96)*sin(a)+(B(-172))*cos(a)],P=[];for(let i=0;i<=20;i++){const q=i/20;P.push([lerp(s[0]+4,e[0],q),lerp(s[1]+8,e[1],q)+(26-pull)*sin(q*PI)])}chainLink(P);ball(e[0],e[1],24);c.beginPath();c.arc(e[0],e[1],11,0,TAU);c.fillStyle='#2a1406';c.fill()});
 // yoke
 const yk=()=>curve([[70,B(-186)],[104,B(-212)],[142,B(-206)],[176,B(-120)],[204,B(0)],[204,B(118)],[176,B(158)],[140,B(150)],[150,B(60)],[132,B(-40)],[100,B(-130)]],true);yk();c.lineWidth=10;c.strokeStyle=INK;c.stroke();c.fillStyle=lg(60,-200,220,120,['#fff3c4','#f0c665','#b9812e','#6b3a10']);c.fill();hatch(yk,[60,-220,220,170],.2,8,(x,y)=>cl((x-110-(y+200)*.18)/80),'rgba(56,20,2,.75)');for(const[x,y]of[[112,-186],[136,-120],[158,-46],[172,28],[172,104]])ball(x,B(y),9.5,GOLD,3);save(()=>{c.beginPath();c.arc(158,B(-8),38,0,TAU);c.fillStyle='#120807';c.fill();c.lineWidth=5;c.strokeStyle=GOLD[3];c.stroke();mark(158,B(-7),45);c.fillStyle=GOLD[3];c.fill('evenodd')});
 // head
 save(()=>{c.translate(236,B(-72));c.rotate(.30+nd);
  const horn=(far)=>{const P=far?[[6,-46],[40,-120],[112,-168],[186,-158]]:[[-8,-40],[22,-128],[104,-192],[204,-190]],Q=[];for(let i=0;i<=22;i++){const t=i/22,m=1-t;Q.push([m**3*P[0][0]+3*m*m*t*P[1][0]+3*m*t*t*P[2][0]+t**3*P[3][0],m**3*P[0][1]+3*m*m*t*P[1][1]+3*m*t*t*P[2][1]+t**3*P[3][1]])}const n=Q.map((p,i)=>{const a=Q[max(i-1,0)],b=Q[min(i+1,22)],l=hypot(b[0]-a[0],b[1]-a[1]);return[-(b[1]-a[1])/l,(b[0]-a[0])/l]}),wd=i=>(far?17:21)*(1-i/22)**.75+1.5;const S=()=>poly(Q.map((p,i)=>[p[0]+n[i][0]*wd(i),p[1]+n[i][1]*wd(i)]).concat(Q.map((p,i)=>[p[0]-n[i][0]*wd(i),p[1]-n[i][1]*wd(i)]).reverse()),true);S();c.lineWidth=8;c.strokeStyle=INK;c.stroke();c.fillStyle=lg(0,-40,200,-190,far?[GOLD[1],GOLD[2],GOLD[3]]:['#6b3d10','#d9a548','#fff3c4']);c.fill();save(()=>{S();c.clip();for(let i=1;i<12;i++){const p=Q[i],q=wd(i);c.beginPath();c.moveTo(p[0]+n[i][0]*q,p[1]+n[i][1]*q);c.lineTo(p[0]-n[i][0]*q,p[1]-n[i][1]*q);c.lineWidth=3;c.strokeStyle='rgba(50,20,4,.65)';c.stroke()}})};
  horn(true);
  const hd=()=>curve([[-44,-44],[-6,-58],[44,-50],[92,-26],[146,8],[182,34],[190,66],[168,92],[132,92],[96,80],[52,76],[6,72],[-40,56],[-62,8]],true);hd();c.lineWidth=10;c.strokeStyle=INK;c.stroke();c.fillStyle=lg(-40,-50,150,100,['#3a2118','#1c1210','#0a0707','#060404']);c.fill();
  hatch(hd,[-70,-70,200,100],.5,6.5,(x,y)=>cl(1.0*exp(-(((y+48-(x>40?(x-40)*.56:0))/17)**2))+.45*exp(-(((x-20)/50)**2)-(((y-30)/30)**2))),'rgba(255,190,104,.9)');
  save(()=>{curve([[-34,-34],[-86,-62],[-128,-40],[-96,-14],[-46,-8]],true);c.lineWidth=8;c.strokeStyle=INK;c.stroke();c.fillStyle=lg(-120,-50,-40,0,['#7a4326','#22140f']);c.fill()});
  save(()=>{c.beginPath();c.moveTo(34,-14);c.quadraticCurveTo(56,-30,80,-8);c.quadraticCurveTo(56,4,34,-14);c.closePath();c.fillStyle='#070303';c.fill();c.lineWidth=3;c.strokeStyle='rgba(240,170,90,.8)';c.stroke();c.beginPath();c.arc(60,-12,8,0,TAU);c.fillStyle='#ffb347';c.fill();c.beginPath();c.arc(62,-12,3.4,0,TAU);c.fillStyle='#160603';c.fill();c.beginPath();c.moveTo(28,-26);c.quadraticCurveTo(58,-40,88,-14);c.lineWidth=8;c.strokeStyle='#060303';c.stroke();glow(60,-12,64,'rgba(255,150,50,.9)',.75)});
  save(()=>{c.beginPath();c.ellipse(166,46,12,8,.7,0,TAU);c.fillStyle='#000';c.fill();c.lineWidth=2.6;c.strokeStyle='rgba(240,170,90,.8)';c.stroke();curve([[176,78],[150,76],[118,66]]);c.lineWidth=4;c.strokeStyle='rgba(0,0,0,.9)';c.stroke();c.beginPath();c.arc(176,82,19,-1.2,3.7);c.lineWidth=11;c.strokeStyle=INK;c.stroke();c.lineWidth=6.5;c.strokeStyle=GOLD[3];c.stroke()});
  horn(false);curve([[-40,-46],[-14,-34],[10,-50],[24,-34],[-6,-12],[-36,-20]],true);c.fillStyle='#120b0a';c.fill();
  // breath
  for(let k=0;k<9;k++){const q=((k/9+w*1)%1),x=190+q*150,y=56-q*26+12*sin(k*2+q*5);save(()=>{c.globalAlpha=(1-q)*sm(0,.15,q)*.75;c.beginPath();const R=12+q*46;for(let i=0;i<=22;i++){const t=i/22*PI*1.7-1+k,rr=R*(1-i/22*.6);i?c.lineTo(x+cos(t)*rr,y+sin(t)*rr*.7):c.moveTo(x+cos(t)*rr,y+sin(t)*rr*.7)}c.lineWidth=3-q*1.6;c.strokeStyle='#ffe2ac';c.stroke()})}
 })});
 // sparks and dust thrown back from the hooves and the drag
 save(()=>{c.globalCompositeOperation='lighter';for(let i=0;i<260;i++){const n=3+floor(r()*5),q=(r()+u*n)%1,src=r(),x0=src<.55?sx+60+r()*150:(src<.8?452:740)+r()*70,a=PI+.25+r()*1.1,v=120+r()*430,x=x0+cos(a)*v*q,y=ground(x0)+6+sin(a)*v*q*.95+330*q*q,s=r();c.strokeStyle=`rgba(255,${150+s*90},${50+s*90},${(1-q)*(.4+.6*s)})`;c.lineWidth=1.2+2.8*s*(1-q*.6);c.beginPath();c.moveTo(x,y);c.lineTo(x-cos(a)*13*(1-q),y-(sin(a)*13+q*16)*(1-q));c.stroke()}
  for(let i=0;i<90;i++){const q=(r()+u*(1+floor(r()*2)))%1,x=r()*W-q*200,y=1400-q*1100*r(),s=r();c.fillStyle=`rgba(255,${180+50*s},${110+60*s},${sin(q*PI)*.55*s})`;c.beginPath();c.arc(x,y,1+2.4*s,0,TAU);c.fill()}})}
