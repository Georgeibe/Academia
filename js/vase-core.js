/* The engine of the vase paintings (vase/*.html): figures in the Attic red-figure manner, the company of speakers, the Greek text with
   its word cards, the steps. A dialogue is a script of its own (js/vase-sophist.js, js/vase-meno.js): it gives vase() its speakers, their
   places and its pictures. Drawing: canvas, no libraries. Units: 660 high, ground at 562; a picture stands on y=0, about 330 high, x=0 in the middle. */
const $=i=>document.getElementById(i),still=matchMedia('(prefers-reduced-motion:reduce)').matches;
const cv=$('c'),g=cv.getContext('2d'),H=660,GY=562,K='#17110e',C='#d9773f',LT='#f0a468',WH='#f4e6cf',RD='#9c3040',DM='#a55c33',S=35,CYC=2*S/.6;
let W=1000,k=1,now=0,vq=0,va=0,vis='',vt=0,D=null,DLG=null,step=0,lang='en',showTr=true,sel=null;
const lerp=(a,b,t)=>a+(b-a)*t,cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ease=t=>t*t*(3-2*t);
const path=(d,f,s,w)=>{const p=typeof d=='string'?new Path2D(d):d;if(f){g.fillStyle=f;g.fill(p)}if(s){g.strokeStyle=s;g.lineWidth=w||2;g.stroke(p)}};
const line=(pts,c,w)=>{g.beginPath();pts.forEach((p,i)=>i?g.lineTo(...p):g.moveTo(...p));g.strokeStyle=c;g.lineWidth=w;g.stroke()};
const at=(x,y,s,f,r=0)=>{g.save();g.translate(x,y);g.rotate(r);g.scale(s,Math.abs(s));f();g.restore()};
// tapered limb from a to b
const limb=(a,b,w1,w2,f,c,bulge=0)=>{const dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1,nx=-dy/l,ny=dx/l,m=[lerp(a[0],b[0],.32),lerp(a[1],b[1],.32)];
 g.beginPath();g.moveTo(a[0]+nx*w1,a[1]+ny*w1);g.quadraticCurveTo(m[0]+nx*(w1+bulge),m[1]+ny*(w1+bulge),b[0]+nx*w2,b[1]+ny*w2);g.arc(b[0],b[1],w2,Math.atan2(ny,nx),Math.atan2(-ny,-nx),true);
 g.quadraticCurveTo(m[0]-nx*w1,m[1]-ny*w1,a[0]-nx*w1,a[1]-ny*w1);g.arc(a[0],a[1],w1,Math.atan2(-ny,-nx),Math.atan2(ny,nx),true);g.closePath();g.fillStyle=f;g.fill();g.strokeStyle=c;g.lineWidth=2;g.stroke()};
const ik=(a,b,l1,l2,dir)=>{const dx=b[0]-a[0],dy=b[1]-a[1],d=Math.min(Math.hypot(dx,dy),l1+l2-.5),A=Math.atan2(dy,dx),q=Math.acos(cl((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1));return[a[0]+l1*Math.cos(A+dir*q),a[1]+l1*Math.sin(A+dir*q)]};

const HEAD={
young(p){path('M-14,14L-15,46L8,46L6,24Z',p.f,p.c,2);
 path('M-4,-30C10,-32 19,-25 21,-13L28,4L22,8L24,12L21,15L23,19L19,22C20,29 15,33 8,32C2,31 -4,27 -8,22C-14,26 -19,24 -21,20C-32,10 -34,-5 -27,-17C-21,-27 -12,-30 -4,-30Z',p.f,p.c,2);
 path('M-4,-27C8,-28 15,-23 17,-14C11,-14 7,-9 6,-3C4,4 0,5 -2,12C-6,22 -14,21 -18,17C-28,9 -30,-5 -24,-16C-18,-24 -11,-27 -4,-27Z',p.h,p.o,1.5);
 path('M-7,1C-1,-2 2,4 -2,8C-5,11 -8,8 -7,1Z',p.f,p.l,1.2);eye(p,13,-3);
 if(p.wr)for(let i=0;i<8;i++){const a=2.95+i*.46;at(-5+Math.cos(a)*25,-6+Math.sin(a)*19,1,()=>path('M0,4Q-5,-3 0,-9Q5,-3 0,4Z',p.w),a+1.9)}},
old(p){path('M-15,12L-17,46L8,46L6,24Z',p.f,p.c,2);
 path('M-6,-32C12,-35 24,-26 23,-12C23,-8 19,-7 19,-4C21,-1 29,-1 29,5C29,9 24,10 21,10L24,13C30,22 28,38 17,50C8,46 0,38 -5,26C-12,28 -18,26 -21,22C-32,12 -35,-4 -28,-18C-22,-28 -15,-31 -6,-32Z',p.f,p.c,2);
 path('M-20,-22C-15,-19 -8,-14 -5,-6C-3,2 0,6 5,10C10,13 14,8 20,10L16,14L22,16C27,24 25,36 17,46C9,42 3,35 -1,24C-8,26 -15,25 -19,20C-29,11 -31,-9 -20,-22Z',p.h,p.o,1.5);
 for(const d of ['M4,18Q8,30 15,39','M10,17Q14,27 18,35','M-20,-12Q-14,0 -13,14','M-25,-6Q-22,6 -17,15'])path(d,0,p.f,1.2);
 path('M-10,-1C-4,-4 -1,2 -5,7C-8,9 -11,6 -10,-1Z',p.f,p.l,1.2);eye(p,13,-3);line([[8,-17],[19,-17]],p.l,1.1)},
wind(p){HEAD.old(p);for(let i=0;i<6;i++){const a=2.6+i*.42;line([[-6+Math.cos(a)*24,-8+Math.sin(a)*20],[-6+Math.cos(a)*42-6,-8+Math.sin(a)*34]],p.l,3)}},
girl(p){HEAD.young(p);path('M-26,-14C-44,-20 -46,2 -29,3Z',p.h,p.l,2)}};
const eye=(p,x,y)=>{path(`M${x-6},${y+1}Q${x+1},${y-5} ${x+7},${y}Q${x},${y+4} ${x-6},${y+1}Z`,p.e,p.l,1.3);g.beginPath();g.arc(x+2,y-.4,2,0,7);g.fillStyle=p.l;g.fill();path(`M${x-7},${y-7}Q${x+1},${y-12} ${x+8},${y-7}`,0,p.l,1.6)};
const INK={f:C,l:K,c:K,h:K,o:C,w:WH,e:LT},OUT={f:K,l:C,c:C,h:K,o:C,w:C,e:K};
const FACE='M-4,-30C10,-32 19,-25 21,-13L28,4L22,8L24,12L21,15L23,19L19,22C20,29 15,33 8,32C2,31 -4,27 -8,22C-14,26 -19,24 -21,20C-32,10 -34,-5 -27,-17C-21,-27 -12,-30 -4,-30Z';
const HAIR='M-4,-27C8,-28 15,-23 17,-14C11,-14 7,-9 6,-3C4,4 0,5 -2,12C-6,22 -14,21 -18,17C-28,9 -30,-5 -24,-16C-18,-24 -11,-27 -4,-27Z',EAR='M-7,1C-1,-2 2,4 -2,8C-5,11 -8,8 -7,1Z';
HEAD.beard=p=>{path('M-15,12L-17,46L8,46L6,24Z',p.f,p.c,2);path(FACE,p.f,p.c,2);path(HAIR,p.h,p.o,1.5);path('M-4,8C2,9 6,14 11,12C15,9 19,9 22,11L17,15L22,18C27,28 24,42 14,51C5,46 -5,36 -9,22Z',p.h,p.o,1.5);
 for(const d of['M2,18Q5,32 12,42','M8,18Q11,30 16,40','M-20,-10Q-14,0 -14,12','M-12,-22Q-6,-14 -4,-4'])path(d,0,p.hl||p.f,1.2);path(EAR,p.f,p.l,1.2);eye(p,13,-3);path('M-26,-12C-14,-20 4,-22 17,-16',0,p.w,2.6)};
// Theaetetus has Socrates' snub nose and prominent eyes (Theaetetus 143e)
HEAD.snub=p=>{path('M-14,14L-15,46L8,46L6,24Z',p.f,p.c,2);path('M-4,-31C11,-34 23,-26 22,-12C22,-8 18,-7 18,-4C20,-1 28,-1 28,5C28,9 23,10 21,10L24,13L21,16L23,20L19,23C20,30 15,34 8,33C2,32 -4,28 -8,22C-14,26 -19,24 -21,20C-32,10 -34,-5 -27,-17C-21,-28 -12,-31 -4,-31Z',p.f,p.c,2);path(HAIR,p.h,p.o,1.5);path(EAR,p.f,p.l,1.2);eye(p,12.5,-3)};
HEAD.mad=p=>{for(let i=0;i<7;i++){const a=2.5+i*.4;line([[-6+Math.cos(a)*22,-6+Math.sin(a)*20],[-10+Math.cos(a)*44,-8+Math.sin(a)*38]],p.l,3)}HEAD.beard(p)};
HEAD.giant=p=>{for(let i=0;i<8;i++){const a=2.4+i*.38;line([[-6+Math.cos(a)*22,-6+Math.sin(a)*20],[-10+Math.cos(a)*46,-8+Math.sin(a)*40]],C,3.4)}HEAD.beard(p)};
const GREY={...OUT,h:C,hl:K,o:K};
function man(o){const p=o.p||INK,s=o.s||S,lift=o.lift||20,hem=o.hem||46,q=o.sit||0,bob=-2.5*Math.cos(o.ph*4*Math.PI)+62*q;
 const foot=f=>{f=((f%1)+1)%1;if(f<.6)return[lerp(s,-s,f/.6),0,f>.45?(f-.45)*2.6:0];const u=(f-.6)/.4;return[lerp(-s,s,ease(u)),-lift*Math.sin(Math.PI*u),lerp(.39,-.22,u)*(1-u*u*.6)]};
 const hip=[0,-152+bob],legs=[foot(o.ph+.5),foot(o.ph)].map((F,i)=>{if(q)F=[lerp(F[0],i?60:42,q),lerp(F[1],0,q),lerp(F[2],0,q)];const a=[F[0]-4,F[1]-13],kn=ik(hip,a,76,70,-1);return{F,a,kn}});
 const leg=L=>{limb(L.kn,L.a,10.5,5.5,p.f,p.c,4);at(L.F[0]-4,L.F[1]-3,1,()=>{path('M-9,-11C-13,-4 -12,3 -7,3L26,3C30,1 27,-3 21,-4C13,-6 8,-10 6,-14Z',p.f,p.c,2);line([[19,-1],[25,0]],p.l,1.2)},L.F[2]);
  line([[lerp(L.kn[0],L.a[0],.3)-3,lerp(L.kn[1],L.a[1],.3)],[lerp(L.kn[0],L.a[0],.75)-1,lerp(L.kn[1],L.a[1],.75)]],p.l,1.1)};
 const arm=(sh,h,near)=>{h=[h[0],h[1]+bob];const e=ik(sh,h,52,50,1);limb(sh,e,near?10.5:9,7.5,p.f,p.c,2);limb(e,h,8,4.8,p.f,p.c,2);at(h[0],h[1],1,()=>{path('M-3,-5L9,-5L17,-2L9,0L15,3L7,5L-3,5Z',p.f,p.c,1.6)},Math.atan2(h[1]-e[1],h[0]-e[0]));return h};
 g.lineJoin=g.lineCap='round';
 if(q>.02&&!o.rock){g.save();g.globalAlpha*=q;for(const x of[-34,34])line([[x,-74],[x*1.1,0]],(p.f==C?WH:p.w),5);line([[-44,-76],[42,-76]],(p.f==C?WH:p.w),8);line([[-38,-34],[38,-34]],(p.f==C?WH:p.w),3);g.restore()}
 if(o.wings)for(const r of[-.35,.12])at(-14,-236+bob,1,()=>{path('M0,0C-30,-34 -78,-44 -122,-34C-104,-22 -110,-14 -96,-10C-92,0 -84,4 -70,6C-60,16 -30,20 0,14Z',p.f,p.c,2);for(let i=0;i<5;i++)line([[-14-i*8,-6-i*2],[-58-i*13,2-i*8]],p.l,1.4)},r);
 leg(legs[0]);
 if(o.far){const h=arm([9,-240+bob],o.far,false);o.farItem&&at(h[0]+5,h[1],1,()=>o.farItem(p))}
 leg(legs[1]);
 // body
 path(new Path2D(`M-21,${-254+bob}C-33,${-232+bob} -31,${-195+bob} -27,${-150+bob}L27,${-150+bob}C32,${-188+bob} 33,${-218+bob} 20,${-250+bob}Z`),p.f,p.c,2);
 line([[10,-228+bob],[22,-216+bob],[25,-212+bob]],p.l,1.4);
 // cloak hem follows the legs
 const sx=L=>{const y=-hem;const u=cl((y-L.kn[1])/(L.a[1]-L.kn[1]));return lerp(L.kn[0],L.a[0],u)};
 const fx=Math.max(sx(legs[0]),sx(legs[1]))+17,bx=Math.min(sx(legs[0]),sx(legs[1]))-19-(o.flow||0),kx=Math.max(legs[0].kn[0],legs[1].kn[0])*.72+15,kb=Math.min(legs[0].kn[0],legs[1].kn[0],-6)-18;
 const top=o.chiton?-252:-214,y1=top+bob,y2=o.chiton?-250+bob:-203+bob;
 if(q>.5){const kn=legs[1].kn,kx2=Math.max(legs[0].kn[0],kn[0])+13,ky=kn[1]-13,an=Math.max(sx(legs[0]),sx(legs[1])),ab=Math.min(sx(legs[0]),sx(legs[1]));
  path(`M-31,${y1}C-38,-120 -46,-92 -38,-72L${ab-10},-66Q${ab-20},-58 ${ab-19},${-hem+4}L${lerp(ab,an,.2)},${-hem-3}L${lerp(ab,an,.6)},${-hem+7}L${an+17},${-hem-2}Q${kx2+3},-62 ${kx2},${ky+14}Q${kx2-2},${ky-3} ${kx2-20},${ky-3}Q38,${ky-10} 30,${y2}C12,-118 -14,-124 -31,${y1}Z`,p.f,p.c,2);
  for(let i=0;i<5;i++){const u=i/4;path(`M${lerp(-24,22,u)},${-122+u*14}Q${lerp(-30,40,u)},${lerp(-84,ky+4,u)} ${lerp(-20,kx2-14,u)},${lerp(-76,ky+12,u)}`,0,p.l,i%2?1.2:1.9);if(i)path(`M${lerp(ab-10,kx2-8,u)},${lerp(-62,ky+16,u)}Q${lerp(ab-14,an+14,u)},-56 ${lerp(ab-13,an+12,u)},${-hem-6}`,0,p.l,1.3)}
  path(`M${ab-18},${-hem-7}L${an+16},${-hem-12}`,0,p.l,3)}
 else{ path(`M-31,${y1}C-34,${-190+bob} -34,${-160+bob} ${kb},-112Q${bx-3},${-hem-22} ${bx},${-hem+3}`+[.2,.4,.6,.8,1].map((u,i)=>`L${lerp(bx,fx,u-.1)},${-hem+(i%2?-4:7)}L${lerp(bx,fx,u)},${-hem+(i%2?6:-3)}`).join('')+`Q${kx+4},-84 ${kx},-108Q31,${-150+bob} 30,${y2}C12,${(o.chiton?-240:-178)+bob} -14,${(o.chiton?-240:-184)+bob} -31,${y1}Z`,p.f,p.c,2);
 for(let i=0;i<6;i++){const u=(i+.6)/6.2,a=lerp(-26,25,u),m=lerp(kb+8,kx-8,u);path(`M${a},${(o.chiton?-236:-184)+bob+Math.abs(u-.5)*-18}Q${m},-128 ${lerp(bx+5,fx-5,u)},${-hem-3}`,0,p.l,i%2?1.2:2)}
 path(`M${bx+1},${-hem-9}L${fx-2},${-hem-10}`,0,p.l,3.2);}
 if(!o.chiton){path(`M-32,${-219+bob}C-14,${-190+bob} 12,${-182+bob} 31,${-210+bob}L31,${-196+bob}C12,${-166+bob} -16,${-172+bob} -33,${-200+bob}Z`,p.f,p.c,2);path(`M-26,${-203+bob}C-10,${-184+bob} 12,${-176+bob} 28,${-198+bob}`,0,p.l,1.4);
  path(`M4,${-256+bob}C18,${-256+bob} 24,${-246+bob} 31,${-206+bob}L20,${-196+bob}C18,${-226+bob} 14,${-240+bob} 2,${-250+bob}Z`,p.f,p.c,2)}
 else if(q<.5)path(`M-30,${-172+bob}Q0,${-160+bob} 30,${-172+bob}`,0,p.l,4);
 at(1,-293+bob,1,()=>g.scale(o.look,1)||(o.hat&&path('M-34,8C-46,18 -42,44 -26,48C-20,36 -22,18 -34,8Z',p.f,p.c,2),HEAD[o.head](p)),0);
 const h=o.near;if(o.staff){const q=o.staff;line([[q[0]+4,q[1]-34],[q[0]+4+(q[2]||0),6]],p.c,9);line([[q[0]+4,q[1]-34],[q[0]+4+(q[2]||0),6]],LT,5);line([[q[0]-6,q[1]-36],[q[0]+13,q[1]-35]],LT,6)}
 arm([-7,-238+bob],h,true)}

const roll=p=>{path('M-7,-17L7,-17L7,17L-7,17Z',p.w,K,2);line([[-1,-13],[-1,13]],K,1.3)};
const label=(s,x,y,c,z=19)=>{g.font=`700 ${z}px "Gentium Book Plus",serif`;g.textAlign='center';g.fillStyle=c;g.fillText(s,x,y)};
const fig=(x,y,s,o)=>at(x,y,Math.abs(s),()=>{g.scale(o.dir||1,1);man({look:1,ph:.07,p:OUT,head:'beard',...o})});
const wallAt=(x,y,w,h)=>{ const box=(x,y,w,h)=>{g.fillStyle=K;g.fillRect(x,y,w,h);g.strokeStyle=C;g.lineWidth=2.5;g.strokeRect(x,y,w,h);g.lineWidth=1.1;for(let r=0,yy=y+24;yy<y+h;yy+=24,r++){line([[x,yy],[x+w,yy]],C,1.1);for(let xx=x+(r%2?20:42);xx<x+w;xx+=44)line([[xx,yy-24],[xx,yy]],C,1.1)}};
 const teeth=(x,y,w)=>{for(let i=x;i<x+w-10;i+=34){g.fillStyle=C;g.fillRect(i,y-18,20,18)}};
 box(x,y,w,h);teeth(x,y,w)};
const scrollBait=()=>{path('M-9,-18L9,-18L9,18L-9,18Z',WH,K,2);line([[-12,-19],[12,-19]],WH,4);line([[-12,19],[12,19]],WH,4);for(const y of[-9,-2,5])line([[-5,y],[5,y]],K,1.3)};
// a rich and well-born youth: wreath and purse
const youth=d=>{man({look:1,ph:.07+d*.5,p:{...OUT,w:LT,wr:1},head:'young',near:[lerp(56,64,d),-236+swing(d)*4],far:[30,-176]});path('M26,-172C10,-160 12,-136 28,-134C44,-136 46,-160 32,-172Z',LT,K,1.5);line([[24,-170],[34,-170]],K,2)};
const swing=q=>still?0:Math.sin(now/700+q);

/* ---------- things and helpers that more than one picture uses ---------- */
const memN={},sn=v=>{if(D[step].v==v)memN[v]=+D[step].n;return memN[v]||0};
const balance=(l,rr,a,b)=>{const q=swing(0)*4;line([[0,0],[0,-318]],C,8);path('M-44,6L44,6L26,-10L-26,-10Z',C);line([[-140,-300+q],[140,-300-q]],LT,6);g.beginPath();g.arc(0,-312,9,0,7);g.fillStyle=LT;g.fill();
 for(const[x,y,f,n]of[[-140,q,l,a],[140,-q,rr,b]]){line([[x,-300+y],[x-66,-64+y]],LT,1.6);line([[x,-300+y],[x+66,-64+y]],LT,1.6);at(x,-66+y,1,f);path(`M${x-72},${-66+y}L${x+72},${-66+y}Q${x+50},${-40+y} ${x},${-38+y}Q${x-50},${-40+y} ${x-72},${-66+y}Z`,C,K,2);label(n,x,-14+y,WH,16)}line([[-210,8],[210,8]],C,2)};
const LEAF=new Path2D('M0,12L-2,4L-10,8L-8,1L-17,-1L-9,-6L-11,-15L-3,-10L0,-20L3,-10L11,-15L9,-6L17,-1L8,1L10,8L2,4Z');
const sun=(x,y,q=1)=>at(x,y,q,()=>{g.beginPath();g.arc(0,0,15,0,7);g.fillStyle=WH;g.fill();for(let i=0;i<12;i++){const a=i*.5236;line([[Math.cos(a)*20,Math.sin(a)*20],[Math.cos(a)*30,Math.sin(a)*30]],WH,2.4)}});
const plane=(c,l)=>{path('M-7,2C-4,-30 -6,-50 -10,-66L10,-66C6,-50 4,-30 9,2Z',c,K,1.4);for(const[x,y]of[[-22,-74],[0,-92],[22,-76],[-10,-62],[13,-60],[-2,-76]])at(x,y,1.25,()=>path(LEAF,c,l||K,1.4))};
const beastie=c=>{path('M-34,-24C-20,-32 10,-30 22,-30L30,-44L34,-38L46,-32L44,-25L32,-23C28,-16 18,-13 12,-13L-26,-12C-36,-12 -38,-20 -34,-24Z',c,K,1.4);for(const x of[-28,-18,8,18])line([[x,-14],[x-2,2]],c,4);path('M-34,-22Q-48,-28 -46,-42',0,c,3)};
const LIT=()=>({...INK,w:WH});
const hole=(x,y,q=1)=>at(x,y,q,()=>{g.beginPath();g.arc(0,0,78,0,7);g.fillStyle='#060403';g.fill();g.save();g.setLineDash([7,11]);g.lineDashOffset=still?0:now/90;g.strokeStyle=DM;g.lineWidth=2.4;g.stroke();g.beginPath();g.arc(0,0,90,0,7);g.setLineDash([3,15]);g.lineDashOffset=still?0:-now/70;g.stroke();g.restore();for(let i=0;i<14;i++){const a=i*.4488,u=still?.5:(now/2600+i*.37)%1,q0=lerp(134,98,u);g.save();g.globalAlpha*=Math.sin(u*3.14)*.8;line([[Math.cos(a)*q0,Math.sin(a)*q0],[Math.cos(a)*(q0+12),Math.sin(a)*(q0+12)]],DM,2);g.restore()}});
const tag=(w,z=20,f=WH,c=K)=>{g.font=`700 ${z}px "Gentium Book Plus",serif`;const h=g.measureText(w).width/2+10;path(`M${-h},${-z*.85}L${h},${-z*.85}L${h},${z*.6}L${-h},${z*.6}Z`,f,K,2);label(w,0,z*.26,c,z)};
const fishy=(c,s=1)=>{g.save();g.scale(s,s);path('M22,0C12,-9 -6,-8 -16,0L-27,-8L-24,0L-27,8L-16,0C-6,8 12,8 22,0Z',c,K,1);g.restore()};
const pole=(a,b,w=4)=>line([a,b],LT,w);
const amphora=()=>path('M-8,-46L8,-46L7,-34C24,-28 24,0 4,34L-4,34C-24,0 -24,-28 -7,-34ZM-8,-42C-24,-42 -24,-24 -16,-20M8,-42C24,-42 24,-24 16,-20',K,LT,2.4);
const lyre=()=>{path('M-20,18C-26,-10 -34,-28 -18,-48M20,18C26,-10 34,-28 18,-48',0,LT,4);line([[-24,-40],[24,-40]],LT,4);path('M-22,14C-24,40 24,40 22,14Z',C,K,1.5);for(const x of[-8,-3,3,8])line([[x,-40],[x,22]],WH,1.1)};
const wreath=()=>{for(let i=0;i<14;i++){const a=i*.449;at(Math.cos(a)*20,Math.sin(a)*20,.8,()=>path('M0,5Q-5,-3 0,-10Q5,-3 0,5Z',WH),a+2.2)}};
const talk=(x,y,n=3)=>{for(let i=0;i<n;i++){const u=still?.5:((now/900+i/n)%1);g.save();g.globalAlpha*=1-Math.abs(u-.5)*1.6;path(`M${x+u*34},${y-8-u*9}q${7+u*5},${8+u*9} 0,${16+u*18}`,0,WH,2.2);g.restore()}};
const heads=a=>{for(const[x,y]of a)at(x,y,.7,()=>{g.scale(-1,1);HEAD.beard({...OUT,w:C});path('M-26,44Q-34,64 -34,92L24,92Q24,62 8,44Z',K,C,2)})};
const SP={f:K,l:WH,c:WH,h:K,o:WH,w:WH,e:K};
const eid=(o={})=>man({look:1,ph:.07,p:SP,head:'girl',wings:1,chiton:1,hem:36,near:[56,-214],far:[40,-250],...o});
HEAD.king=p=>{HEAD.beard(p);path('M-31,-10C-36,-52 -6,-72 14,-58C22,-50 10,-46 8,-40L20,-16C2,-24 -16,-20 -31,-10Z',p.w,K,2);path('M-31,-10C-34,6 -30,22 -22,30',0,p.w,5)};
const sieve=(x,y)=>{const a=swing(0)*9;at(x+a,y,1,()=>{path('M-34,-8C-34,-18 34,-18 34,-8L30,10C28,18 -28,18 -30,10Z',K,LT,2.6);for(let i=-3;i<4;i++)line([[i*8,-12],[i*7,14]],LT,1);line([[-32,0],[32,0]],LT,1)});for(let i=0;i<16;i++){const u=still?i/16:(now/700+i/16)%1;g.beginPath();g.arc(x-22+(i*17%44),y+18+u*(-y-28),2.3,0,7);g.fillStyle=WH;g.fill()}path(`M${x-34},2Q${x},-34 ${x+34},2Z`,WH,K,1.5)};
const bough=(a,b,t,w0,w1,c,bend)=>{ // tapered, growing
 const q=[lerp(a[0],b[0],.35),lerp(a[1],b[1],.35)+bend],B=u=>[(1-u)**2*a[0]+2*u*(1-u)*q[0]+u*u*b[0],(1-u)**2*a[1]+2*u*(1-u)*q[1]+u*u*b[1]],L=[],R=[];
 for(let i=0;i<=12;i++){const u=t*i/12,p=B(u),p2=B(u+.01),d=Math.atan2(p2[1]-p[1],p2[0]-p[0])+Math.PI/2,w=lerp(w0,w1,u);L.push([p[0]+Math.cos(d)*w,p[1]+Math.sin(d)*w]);R.unshift([p[0]-Math.cos(d)*w,p[1]-Math.sin(d)*w])}
 g.beginPath();[...L,...R].forEach((p,i)=>i?g.lineTo(...p):g.moveTo(...p));g.closePath();g.fillStyle=c;g.fill();return B(t)};
const leaf=(x,y,r,s,c)=>at(x,y,1,()=>{g.scale(s,s);path('M0,0C8,-8 8,-20 0,-30C-8,-20 -8,-8 0,0Z',c,K,1.5);line([[0,-3],[0,-23]],K,1)},r+(still?0:Math.sin(now/900+x)*.07));

/* ---------- helpers for the pictures: ground, captions, animals, buildings ---------- */
const gr=(a,b=-a)=>line([[a,2],[b,2]],C,2),cap=(s,c=C,x=0,z=18)=>label(s,x,36,c,z),hi=(s,c=WH,x=0,y=-326,z=19)=>label(s,x,y,c,z);
const disc=(x,y,r,f,s=K,w=3)=>{g.beginPath();g.arc(x,y,r,0,7);if(f){g.fillStyle=f;g.fill()}if(s){g.strokeStyle=s;g.lineWidth=w;g.stroke()}};
const dash=(f,d=[7,8])=>{g.save();g.setLineDash(d);g.lineDashOffset=still?0:-now/70;f();g.restore()};
const fade=(a,f)=>{g.save();g.globalAlpha*=a;f();g.restore()};
const arrow=(a,b,c=WH,w=3)=>{line([a,b],c,w);const r=Math.atan2(b[1]-a[1],b[0]-a[0]);at(b[0],b[1],1,()=>path('M6,0L-9,-7L-9,7Z',c),r)};
const flowU=(i,n,T=2600)=>still?(i+.5)/n:(now/T+i/n)%1;
const horse=(c=C,run=0)=>{const L=run?[[-62,-6],[-30,-18],[36,-18],[70,-10]]:[[-44,0],[-30,0],[34,0],[48,0]];for(const[i,x]of[-40,-28,30,42].entries()){const w=run&&!still?Math.sin(now/110+i*1.7)*12:0;line([[x,-66],[(x+L[i][0])/2+4,-36+w*.3],[L[i][0]+w,L[i][1]]],c,8)}
 path('M-52,-84C-30,-100 14,-96 38,-98L58,-132L70,-154L78,-146L98,-128L108,-114L100,-106L84,-112L74,-104C72,-86 60,-62 40,-60C8,-54 -24,-56 -46,-62C-58,-66 -60,-78 -52,-84Z',c,K,2);path('M34,-98L52,-132L68,-154L58,-154L38,-128L22,-98Z',DM,K,1.4);path('M-54,-82C-76,-84 -84,-56 -78,-30C-70,-44 -66,-58 -52,-68Z',DM,K,1.4);g.beginPath();g.arc(82,-132,2.6,0,7);g.fillStyle=K;g.fill()};
const rider=(p,o={})=>{at(-2,-44,.62,()=>man({look:1,ph:.07,sit:1,rock:1,p,head:'young',chiton:1,hem:96,near:[62,-170],far:[50,-176],...o}))};
const owl=(c=WH)=>{path('M-15,-34C-20,-10 -14,10 0,14C14,10 20,-10 15,-34C10,-46 -10,-46 -15,-34Z',c,K,2);for(const x of[-7,7]){disc(x,-28,6,K,0);disc(x,-28,2.4,c,0)}path('M-3,-22L3,-22L0,-14Z',K);for(let i=0;i<3;i++)path(`M-8,${-8+i*7}q8,6 16,0`,0,K,1.4)};
const bee=(c=C)=>{const f=still?0:Math.sin(now/60)*.3;for(const s of[-1,1])at(0,-5,1,()=>path('M0,0C-4,-16 12,-22 14,-10C14,-3 6,0 0,0Z',WH,K,1),s*.35+f);path('M-13,0C-10,-8 10,-8 14,0C10,8 -10,8 -13,0Z',c,K,1.6);for(const x of[-6,0,6])line([[x,-5.5],[x,5.5]],K,2.6)};
const rayFish=(q=1)=>{const w=still?0:Math.sin(now/600)*5;path(`M0,-58C44,-60 84,${-26+w} 92,0C80,${26-w} 40,44 12,46L6,70L10,128L-2,128L-6,70L-12,46C-40,44 -80,${26-w} -92,0C-84,${-26+w} -44,-60 0,-58Z`,C,K,3);path('M-14,70L-34,84L-10,96ZM14,96L30,108L10,116Z',C,K,2);for(const x of[-16,16]){disc(x,-30,5,K,0);disc(x,-30,2,WH,0)}for(let i=0;i<5;i++)path(`M${-52+i*8},${-14+i*6}Q0,${6+i*8} ${52-i*8},${-14+i*6}`,0,K,1.3);for(let i=0;i<4;i++){const u=flowU(i,4,1500);fade(Math.sin(u*3.14)*q,()=>{g.beginPath();g.arc(0,0,96+u*46,0,7);g.strokeStyle=WH;g.lineWidth=2.4;g.setLineDash([12,16]);g.stroke()})}};
const zig=(x,y,r,s=1)=>at(x,y,s,()=>path('M-4,-22L8,-6L0,-4L10,20L-10,2L-1,0Z',WH,K,1.4),r);
const mask=(c=WH)=>{path('M-34,-52C0,-66 36,-52 36,-14C36,24 14,52 0,56C-16,52 -36,24 -36,-14Z',c,K,3);for(const x of[-14,16]){path(`M${x-9},-14q9,-9 18,0q-9,7 -18,0Z`,K);line([[x-10,-22],[x+10,-29]],K,2)}path('M-14,18Q2,4 18,18Q2,42 -14,18Z',K)};
const house=(c=C)=>{path('M-46,0L-46,-58L46,-58L46,0Z',c,K,2.4);path('M-58,-58L0,-94L58,-58Z',LT,K,2.4);path('M-12,0L-12,-36L12,-36L12,0Z',K)};
const city=()=>{for(const[x,h]of[[-66,70],[0,96],[66,70]]){path(`M${x-26},0L${x-26},${-h}L${x+26},${-h}L${x+26},0Z`,C,K,2.4);for(let i=0;i<3;i++)path(`M${x-26+i*20},${-h}l0,-12l12,0l0,12Z`,C,K,1.6)}path('M-10,0L-10,-40Q0,-52 10,-40L10,0Z',K)};
const soulIn=(x,y,q,o)=>at(x,y,q,()=>eid(o)),ph0={look:1,ph:.07};

/* ---------- the company: walking, sitting down, speaking ---------- */
let settle=()=>{const p=DLG.place(step);for(const i in DLG.A){const a=DLG.A[i];[a.x,a.d,a.q]=p[i];a.mv=null;a.ph=0;a.g=D[step].l[0].s==i?1:0}vis=D[step].v;va=vq=vis?1:0;vt=now-2600;tv=+DLG.isTree(vis);DLG.settle?.()};
function move(){const p=DLG.place(step);for(const i in DLG.A){const a=DLG.A[i],[x,d,q]=p[i];if(Math.abs((a.mv?a.mv.to:a.x)-x)>2){const L=Math.abs(x-a.x),c=Math.max(.5,Math.round(2*L/CYC)/2);a.mv={from:a.x,to:x,t:now,dur:c*1000,c,q}}}}
function stepActors(dt){const p=DLG.place(step),f=1-Math.exp(-dt/150);for(const i in DLG.A){const a=DLG.A[i],[x,d,q]=p[i];
 if(a.mv){if(a.q>.02)a.mv.t=now;else{const u=cl((now-a.mv.t)/a.mv.dur),e=lerp(u,ease(u),.6);a.x=lerp(a.mv.from,a.mv.to,e);a.ph=a.mv.c*e;a.d=lerp(a.d,Math.sign(a.mv.to-a.mv.from),f);if(u>=1){a.ph=0;a.mv=null}}a.q=cl(a.q-dt/500)}
 else{a.d=lerp(a.d,d,f);if(a.d*d>.95)a.q=cl(a.q+(q?1:-1)*dt/600)}
 a.g=lerp(a.g,D[step].l[0].s==i?1:0,f)}}
let gs=1,tiny=false,tv=0,bw=0;
function draw(){const d=cv.height/H;g.setTransform(d,0,0,d,0,0);g.globalAlpha=1;g.fillStyle=K;g.fillRect(0,0,W,H);g.lineJoin=g.lineCap='round';
 const wide=W>1050,e=ease(vq),b=Math.min(1,W/(bw=still||!bw?DLG.span():lerp(bw,DLG.span(),.06)));tv=cl(tv+(DLG.isTree(D[step].v)?1:-1)*.035);const te=still?+DLG.isTree(D[step].v):ease(tv),s=lerp(b,lerp(wide?.68:Math.min(.5,W/1000),wide?.5:.36,te),e),gx=lerp(W/2-20*b,wide?W*lerp(.25,.17,te):W/2,e);
 if(DLG.scene){DLG.scene(e,gx,s);g.globalAlpha=1}else{ // portico
 g.globalAlpha=1-.8*e;g.strokeStyle=DM;g.lineWidth=2;const n=Math.max(2,Math.round(W/270)),st=W/n;
 for(let i=0;i<=n;i++){const x=i*st;path(`M${x-26},540L${x-21},140L${x+21},140L${x+26},540`,0,DM,2);for(const o of[-11,0,11])line([[x+o*1.1,538],[x+o*.9,146]],'#6b3d25',1.4);path(`M${x-34},118L${x+34},118L${x+22},138L${x-22},138Z`,0,DM,2)}
 line([[0,116],[W,116]],DM,2);line([[0,84],[W,84]],DM,2);for(let x=st/6;x<W;x+=st/3)for(const o of[-9,0,9])line([[x+o,86],[x+o,106]],DM,2);
 }
 g.globalAlpha=1;line([[0,564],[W,564]],C,2.5);line([[0,580],[W,580]],'#6b3d25',1.5);
 tiny=!wide&&e>.5;gs=s;at(gx,GY,s,DLG.company);
 if(DLG.isTree(vis)){if(va>.01){g.save();g.globalAlpha=va;DLG.tree(wide);g.restore()}}else if(va>.01&&DLG.V[vis]){g.save();g.globalAlpha=va;const p=DLG.pos?.(vis)||{},edge=gx+DLG.edge()*s,free=W-edge,vs=wide?Math.min(1,(free-16)/(DLG.WD[vis]||440)):Math.min(.78,W/560);at(wide?edge+free/2:W/2,wide?GY-(p.up||0):p.low??332,wide?vs:vs*(p.q??.88),()=>DLG.V[vis](now-vt));g.restore()}
 g.fillStyle=C;g.fillRect(0,0,W,32);for(let x=(W/2)%22-22;x<W+22;x+=22)path(`M${x-9},3L${x-9},17A9,10 0 0 0 ${x+9},17L${x+9},3Z`,K);g.fillRect(0,29,W,3);
 g.fillStyle=K;g.fillRect(0,612,W,48);g.fillStyle=C;g.fillRect(0,614,W,3);g.fillRect(0,654,W,3);
 g.beginPath();for(let x=(W/2)%44-44;x<W+44;x+=44){g.moveTo(x,647);g.lineTo(x,624);g.lineTo(x+34,624);g.lineTo(x+34,640);g.lineTo(x+13,640);g.lineTo(x+13,632);g.lineTo(x+24,632);g.moveTo(x,647);g.lineTo(x+44,647);g.lineTo(x+44,624)}g.strokeStyle=C;g.lineWidth=4;g.lineCap='butt';g.lineJoin='miter';g.stroke();
 const a=DLG.A[D[step].l[0].s],n2=cl((gx+a.x*s)*k,22,W*k-22),no=$('notch');if(Math.abs((+no.dataset.x||0)-n2)>1){no.dataset.x=n2;no.style.left=n2+'px'}}
function tick(t){const dt=Math.min(50,t-now);now=t;stepActors(dt);DLG.step?.(dt);const v=D[step].v;
 if(vis!==v){va=cl(va-dt/300);if(va<=0){vis=v;if(DLG.isTree(v))DLG.treeStart();vt=now+(vq<.5?450:0)}}else if(v&&now>=vt)va=cl(va+dt/500);
 vq=cl(vq+(v?1:-1)*dt/800);draw();requestAnimationFrame(tick)}
function size(){const r=cv.getBoundingClientRect(),p=Math.min(2,devicePixelRatio||1);cv.width=r.width*p;cv.height=r.height*p;k=r.height/H;W=r.width/k;const p2=DLG.place(step);for(const i in DLG.A)if(!DLG.A[i].mv)DLG.A[i].x=p2[i][0];DLG.size?.();draw()}

/* ---------- text ---------- */
function text(){const u=DLG.UI[lang],r=D[step],l0=r.l[0];document.documentElement.lang=lang;for(const i of['ttl','sub','tog','foot'])$(i).textContent=u[i];$('prev').setAttribute('aria-label',u.prev);
 $('next').setAttribute('aria-label',step==D.length-1?u.again:u.next);$('prev').disabled=!step;$('who').textContent=u[l0.s];$('ref').textContent=r.ref;$('cnt').textContent=`${step+1} / ${D.length}`;$('bar').value=step;
 let n=0;const all=r.l.flatMap(l=>l.w);
 $('gr').innerHTML=r.l.map((l,j)=>(j?`<div class="who two">${u[l.s]}</div>`:'')+'<div>'+l.w.map(w=>{const i=n++;return`<span class="w${w.t?' v T'+w.t:''}${sel===i?' on':''}" role="button" tabindex="0" data-i="${i}">${w.f}</span>${w.j?'':' '}`}).join('')+'</div>').join('');
 const has=r.l.some(l=>l.tr[lang]);   // some texts have no translation into one of the languages
 $('tr').textContent=r.l.filter(l=>l.tr[lang]).map(l=>(r.l.length>1?u[l.s].split(' ')[0]+': ':'')+l.tr[lang]).join('\n');$('tr').hidden=!showTr||!has;$('tog').hidden=!has;$('tog').setAttribute('aria-pressed',showTr);
 $('key').innerHTML=[...new Set(all.map(w=>w.t).filter(Boolean))].map(t=>`<b class="T${t}">${u.V[t]}</b>`).join('');
 for(const b of document.querySelectorAll('.lang button'))b.setAttribute('aria-pressed',b.dataset.l==lang);
 const w=sel===null?null:all[sel];$('card').hidden=!w;if(w){$('cf').textContent=w.f.replace(/[.,;·]+$/,'');$('cd').textContent=w.d;$('cm').textContent=w.m[lang];$('cp').textContent=w.p[lang]}
 mem.set({step,tr:showTr});$('back').textContent=u.back;$('back').href=`../index.html#${DLG.id}-${parseInt(r.ref)}-${r.ref.match(/[a-e]/)[0]}`;document.title=`${u.ttl} ${r.ref} · Anagnosis`}
function go(n){if(n<0)return;if(n>=D.length)n=0;const jump=Math.abs(n-step)>1||n<step;step=n;sel=null;if(still||jump){settle();if(still)draw()}else move();text()}
const mem={get(){try{return JSON.parse(localStorage.getItem(DLG.id+'-scene'))||{}}catch{return{}}},set(o){try{localStorage.setItem(DLG.id+'-scene',JSON.stringify(o))}catch{}}};
// the language is the one chosen on the site
const site={get(){try{return JSON.parse(localStorage.getItem('anagnosis'))||{}}catch{return{}}},lang(l){try{localStorage.setItem('anagnosis',JSON.stringify({...site.get(),lang:l}))}catch{}}};
/* dialogue: id (data/<id>.json, data/vase/<id>.json), UI, A speakers, place(step), company(), span(), edge(), V pictures, WD their widths,
   pos(picture) where one stands elsewhere, enter() the first entrance; isTree, tree, treeStart, step, settle, size for a growing tree; scene(e,x,s) another background than the portico (e: 0 the company alone, 1 beside a picture) */
async function vase(dlg){DLG={isTree:()=>false,...dlg};const l0=site.get().lang;lang=DLG.UI[l0]?l0:'en';
for(const i in DLG.A)Object.assign(DLG.A[i],{x:0,ph:0,d:1,q:0,g:0});
try{
 const get=async f=>{const r=await fetch(f);if(!r.ok)throw r.status;return r.json()};
 const[ST,d]=await Promise.all([get(`../data/vase/${DLG.id}.json?v=c1798307211`),get(`../data/${DLG.id}.json?v=c1798307211`)]);
 const word=(f,i)=>{const w=d.W[i-1],L=d.L[w[1]],P=d.P[w[2]],j=f.endsWith('+');return{f:j?f.slice(0,-1):f,j,t:w[3],d:L[1]+(L[7]?' → '+L[7]:''),m:{en:L[3],ru:L[4],ka:L[6]},p:{en:P[0],ru:P[1],ka:P[2]}}};
 let i=1;D=ST.map(([v,n,ref,l])=>({v,...(n?{n}:{}),ref,l:l.map(([s,g,ru,en,ka])=>({s,w:g.split(' ').map(f=>word(f,i++)),tr:{ru,en,ka}}))}));
}catch(e){const p=$('err');p.hidden=false;p.textContent=DLG.UI[lang].fail;return}
const m0=mem.get();step=Math.min(D.length-1,Math.max(0,m0.step|0));showTr=m0.tr!==false;
// #236 or #236b opens that place, unless the reader stopped on that very page
const no=x=>+x.match(/\d+/)[0]*10+' abcde'.indexOf(x.match(/[a-e]/)?.[0]||'a'),m=location.hash.match(/^#(\d{2,3})([a-e])?$/);
if(m&&(m[2]||parseInt(D[step].ref)!=m[1])){const i=D.findIndex(r=>no(r.ref)>=no(m[1]+(m[2]||'a')));if(i>=0)step=i}
$('bar').max=D.length-1;$('bar').addEventListener('input',e=>go(+e.target.value));
$('next').addEventListener('click',()=>go(step+1));$('prev').addEventListener('click',()=>go(step-1));
$('tog').addEventListener('click',()=>{showTr=!showTr;text()});$('x').addEventListener('click',()=>{sel=null;text()});
document.querySelector('.lang').addEventListener('click',e=>{if(e.target.dataset.l){lang=e.target.dataset.l;site.lang(lang);text()}});
const pick=e=>{const w=e.target.closest('.w');if(!w)return;const i=+w.dataset.i;sel=sel===i?null:i;text();$('gr').querySelector(`[data-i="${i}"]`).focus({preventScroll:true})};
$('gr').addEventListener('click',pick);
addEventListener('keydown',e=>{if(e.target.id=='bar')return;if(e.key=='ArrowRight')go(step+1);else if(e.key=='ArrowLeft')go(step-1);else if(e.key=='Escape'){sel=null;text()}else if((e.key=='Enter'||e.key==' ')&&e.target.closest?.('.w')){e.preventDefault();pick(e)}});
settle();if(!step&&!still)DLG.enter?.();
text();new ResizeObserver(size).observe(cv);size();document.fonts?.ready.then(draw);if(!still)requestAnimationFrame(tick)}
