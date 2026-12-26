#!/usr/bin/env python3
"""The painted skin of the turning amphora (img/vase/<text>.webp, shown by js/amphora.js).

usage: python3 tools/vase/amphora.py [sophist | meno | phaedrus]     all if none is named; needs Python Playwright, Chrome and Pillow

The unrolled surface of the vase, 1320 x 600: x = once round, y = from lip to foot. The figures are drawn by js/vase-core.js itself.
"""
import base64, functools, http.server, io, os, socket, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SKIN = r'''

window.skin=()=>{const TW=1320,TH=600;cv.width=TW;cv.height=TH;g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.lineJoin=g.lineCap='round';g.fillStyle=K;g.fillRect(0,0,TW,TH);
 const N=(n,f)=>{for(let i=0;i<n;i++)f((i+.5)*TW/n)},band=(y,h,c)=>{g.fillStyle=c;g.fillRect(0,y,TW,h)};
 band(0,30,C);band(5,20,K);                                                              // lip
 N(22,x=>{at(x,120,1,()=>{path('M0,-52C16,-40 16,-8 0,10C-16,-8 -16,-40 0,-52Z',C);for(const d of[-1,1]){path(`M${d*6},8C${d*26},2 ${d*30},-24 ${d*22},-38C${d*18},-20 ${d*14},-6 ${d*4},4Z`,C)}path('M-28,22Q0,8 28,22',0,C,4)})}); // neck: palmettes
 band(148,5,C);N(66,x=>path(`M${x-7},164L${x+7},164L${x+5},206Q${x},216 ${x-5},206Z`,C)); // shoulder: tongues
 const key=y=>{band(y,3,C);band(y+25,3,C);N(44,x=>path(`M${x-15},${y+21}L${x-15},${y+7}L${x+9},${y+7}L${x+9},${y+17}L${x-3},${y+17}L${x-3},${y+12}`,0,C,3.2))};key(224);key(452);
 const GR=450,q=.585,F=(x,d,o)=>at(x,GR,q,()=>{g.scale(d,1);man({look:1,ph:.07,p:INK,head:'beard',...o})}),L=LIT();
@@FIG@@
 N(30,x=>path(`M${x-19},545L${x},488L${x+19},545Z`,C));band(546,5,C);band(580,20,C);                                                  // rays, foot
 return cv.toDataURL('image/png')};
'''
FIGURES = {'sophist': r''' F(70,1,{hat:1,near:[56,-176],staff:[56,-176,12],far:[62,-236],ph:.12,s:46});F(172,-1,{head:'snub',near:[60,-226],far:[34,-180]});       // the Stranger and Theaetetus
 at(292,GR,q,()=>eid({near:[66,-250],far:[52,-270]}));                                                                               // the soul
 at(420,GR,.5,()=>man({look:1,p:INK,head:'giant',s:54,ph:.1,hem:92,near:[34,-316],far:[4,-320]}));at(429,GR-172,.58,()=>path('M-38,10L-30,-22L-4,-32L28,-24L40,4L20,20L-22,22Z',DM,K,2.4)); // a giant
 F(536,-1,{head:'king',p:L,near:[66,-262],far:[40,-190]});at(536,GR,q,()=>pole([-66,-330],[-66,0],5));                               // a god
 at(640,GR,1.35,()=>plane(C,K));
 at(760,GR,q,()=>{man({look:1,ph:.07,sit:1,rock:1,p:INK,head:'beard',near:[72,-196],far:[60,-180]});path('M-44,2L-40,-74L40,-74L34,2Z',DM,K,2);line([[56,-128],[150,-300]],LT,4);line([[150,-300],[154,-60]],WH,2.4);at(154,-42,1.4,()=>{g.rotate(-1.57);fishy(C,1.3)})}); // the angler
 F(934,1,{p:{...INK,wr:1},head:'young',near:[62,-232],far:[36,-180]});at(976,GR-214*q,.7,lyre);                                       // music
 F(1052,-1,{head:'old',near:[62,-236],far:[36,-180],farItem:roll});                                                                  // Socrates
 at(1160,GR,1.15,()=>{path('M10,-30L30,-60L34,-64L36,-57L45,-54L53,-43L48,-39L38,-43L31,-16Z',C);path('M-34,-26C-20,-34 10,-32 26,-32L31,-16C14,-13 0,-14 -26,-13C-36,-12 -38,-20 -34,-26Z',C);line([[42,-50],[43,-50]],K,2.4);for(let i=0;i<6;i++)line([[27-i*3.4,-55+i*5],[22-i*3.4,-57+i*5]],DM,3);for(const x of[-28,-18,14,24])line([[x,-16],[x-2,1]],C,4);path('M-34,-24Q-46,-18 -44,0',0,DM,4)});
 F(1262,1,{p:{...INK,h:WH,hl:K,o:K},near:[24,-160],far:[36,-180]});                                                                   // Theodorus
''', 'meno': r''' F(70,1,{head:'old',near:[62,-226],far:[36,-180]});F(168,-1,{p:{...INK,wr:1,w:WH},head:'young',near:[56,-206],far:[34,-180]});            // Socrates and Meno
 at(250,GR,q*.74,()=>{g.scale(-1,1);man({look:1,ph:.07,p:INK,head:'young',chiton:1,hem:92,near:[60,-226],far:[34,-180]})});           // the boy
 at(352,GR-74,.86,()=>{path('M-70,-70h140v140h-140Z',DM,K,2);path('M0,-70L70,0L0,70L-70,0Z',C,WH,4);path('M0,-70L0,70M-70,0L70,0',0,K,2)}); // the square on the diagonal
 at(500,GR-92,.86,()=>{path('M0,-58C44,-60 84,-26 92,0C80,26 40,44 12,46L6,70L10,104L-2,104L-6,70L-12,46C-40,44 -80,26 -92,0C-84,-26 -44,-60 0,-58Z',C,K,3);for(const x of[-16,16]){g.beginPath();g.arc(x,-30,5,0,7);g.fillStyle=K;g.fill()}for(let i=0;i<5;i++)path(`M${-52+i*8},${-14+i*6}Q0,${6+i*8} ${52-i*8},${-14+i*6}`,0,K,1.6)}); // the torpedo fish
 at(640,GR,q,()=>eid({near:[66,-250],far:[52,-270]}));                                                                               // the soul that has seen all
 at(766,GR,.98,()=>{path('M-52,-84C-30,-100 14,-96 38,-98L58,-132L70,-154L78,-146L98,-128L108,-114L100,-106L84,-112L74,-104C72,-86 60,-62 40,-60C8,-54 -24,-56 -46,-62C-58,-66 -60,-78 -52,-84Z',C);path('M-54,-82C-76,-84 -84,-56 -78,-30C-70,-44 -66,-58 -52,-68Z',DM);for(const[a,b,c]of[[-40,-56,-50],[-28,-20,-30],[30,44,36],[42,62,70]])line([[a,-66],[b,-34],[c,-3]],C,8);at(-2,-44,.6,()=>man({look:1,ph:.07,sit:1,rock:1,p:INK,hat:1,head:'young',chiton:1,hem:96,near:[62,-170],far:[50,-176]}))}); // a Thessalian horseman
 F(920,1,{p:{...INK,f:WH,h:DM,w:C},s:64,ph:.12,lift:44,head:'young',chiton:1,hem:112,near:[66,-226],far:[-44,-190]});                  // a statue of Daedalus runs away
 at(1030,GR,1.3,()=>plane(C,K));
 F(1130,-1,{near:[62,-250],far:[36,-180]});                                                                                          // Anytus
 F(1250,1,{head:'king',p:L,near:[66,-240],far:[40,-190]});at(1250,GR,q,()=>pole([70,-330],[70,0],5));                                  // Themistocles
''', 'phaedrus': r''' F(66,1,{head:'old',near:[62,-226],far:[36,-180]});F(158,-1,{head:'young',near:[60,-206],far:[36,-180]});at(112,GR-104*q,q,scrollBait);            // Socrates, Phaedrus and the scroll of Lysias
 at(258,GR,1.62,()=>plane(C,K));                                                                                                     // the plane tree
 const TEAM=()=>{const pw=c=>{path('M0,0C-26,-40 -66,-72 -110,-66C-94,-54 -104,-44 -92,-40C-92,-30 -84,-24 -72,-22C-62,-10 -36,2 0,14Z',c,K,2.4);for(let i=0;i<5;i++)line([[-14-i*8,-10-i*4],[-54-i*11,-14-i*10]],K,1.6)};
  for(const[x,c]of[[66,WH],[104,DM]])at(x,-6,1,()=>{horse(c,1);at(-4,-92,.9,()=>pw(c))});path('M-132,-34L-60,-34L-54,-92C-84,-84 -112,-60 -132,-34Z',C,K,2.6);g.beginPath();g.arc(-92,-22,28,0,7);g.strokeStyle=LT;g.lineWidth=5;g.stroke();line([[-92,-50],[-92,6]],LT,3);line([[-120,-22],[-64,-22]],LT,3);
  at(-98,-36,.66,()=>man({look:1,ph:.05,p:INK,head:'beard',wings:1,near:[84,-214],far:[66,-200]}));line([[-42,-176],[62,-128]],WH,2);line([[-42,-174],[132,-118]],WH,2)};
 at(500,GR,.86,TEAM);                                                                                                                   // the winged team of the soul
 at(716,GR,q,()=>man({look:1,ph:.05,p:{...INK,wr:1,w:WH},head:'young',wings:1,chiton:1,hem:110,near:[66,-270],far:[44,-236]}));       // Eros
 at(836,GR-96,2,()=>{for(const s of[-1,1])at(0,-4,1,()=>{g.scale(s,1);path('M0,0C16,-6 26,14 20,38C10,34 2,18 0,0Z',WH,K,1.4)});path('M-9,-8C-10,8 -6,24 0,32C6,24 10,8 9,-8Z',C,K,1.6);path('M-12,-8C-10,-20 10,-20 12,-8Z',DM,K,1.4);for(const s of[-1,1]){g.beginPath();g.arc(s*10,-12,3.6,0,7);g.fillStyle=WH;g.fill()}for(let i=0;i<3;i++)line([[-7+i,6+i*7],[7-i,6+i*7]],K,1.5)}); // a cicada
 at(950,GR,q,()=>{man({look:1,ph:.07,p:L,head:'beard',near:[66,-212],far:[52,-190]});path('M-40,-336L40,-336L36,-222L-34,-222Z',K);at(0,-262,1,()=>{path('M-10,16C-26,0 -22,-30 0,-34C22,-36 30,-16 20,-2C14,8 8,14 8,24L-10,24Z',WH,K,2.4);path('M20,-18C50,-20 64,0 62,24C50,4 36,-4 18,-4Z',K,WH,2)});at(68,-212,1,scrollBait)}); // Theuth with the letters
 F(1070,-1,{p:L,sit:1,near:[70,-220],far:[36,-180]});                                                                                // Thamus the king
 F(1180,1,{head:'giant',chiton:1,hem:100,near:[66,-212],far:[52,-190]});at(1180,GR,q,()=>{for(const s of[-1,1])path(`M${s*8+2},-318Q${s*30},-336 ${s*20+4},-352`,0,LT,7);for(let i=0;i<6;i++)path(`M${48+i*8},-228h7v${44-i*6}h-7Z`,LT,K,1.4)}); // Pan
 at(1264,GR,.95,()=>plane(DM,K));
'''}
s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
threading.Thread(target=http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(Q, directory=R)).serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    core = open(os.path.join(R, 'js/vase-core.js'), encoding='utf8').read()
    for t in sys.argv[1:] or FIGURES:
        body = core + SKIN.replace('@@FIG@@', FIGURES[t])
        pg = b.new_context(reduced_motion='reduce').new_page(); pg.on('pageerror', lambda e: print('page error:', e))
        pg.route('**/js/vase-core.js*', lambda r: r.fulfill(body=body, content_type='text/javascript; charset=utf-8'))
        pg.goto(f'http://127.0.0.1:{port}/vase/{t}.html'); pg.wait_for_selector('#gr .w', timeout=20000); pg.wait_for_timeout(500)
        im = Image.open(io.BytesIO(base64.b64decode(pg.evaluate('skin()').split(',')[1]))).convert('RGB')
        im.save(os.path.join(R, f'img/vase/{t}.webp'), quality=82, method=6)
