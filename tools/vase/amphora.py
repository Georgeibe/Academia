#!/usr/bin/env python3
"""The painted skin of the turning amphora (img/vase/sophist.webp, shown by js/amphora.js).

usage: python3 tools/vase/amphora.py          needs Python Playwright, Chrome and Pillow

The unrolled surface of the vase, 1320 x 600: x = once round, y = from lip to foot. The figures are drawn by js/vase-sophist.js itself.
"""
import base64, functools, http.server, io, os, socket, threading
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
 F(70,1,{hat:1,near:[56,-176],staff:[56,-176,12],far:[62,-236],ph:.12,s:46});F(172,-1,{head:'snub',near:[60,-226],far:[34,-180]});       // the Stranger and Theaetetus
 at(292,GR,q,()=>eid({near:[66,-250],far:[52,-270]}));                                                                               // the soul
 at(420,GR,.5,()=>man({look:1,p:INK,head:'giant',s:54,ph:.1,hem:92,near:[34,-316],far:[4,-320]}));at(429,GR-172,.58,()=>path('M-38,10L-30,-22L-4,-32L28,-24L40,4L20,20L-22,22Z',DM,K,2.4)); // a giant
 F(536,-1,{head:'king',p:L,near:[66,-262],far:[40,-190]});at(536,GR,q,()=>pole([-66,-330],[-66,0],5));                               // a god
 at(640,GR,1.35,()=>plane(C,K));
 at(760,GR,q,()=>{man({look:1,ph:.07,sit:1,rock:1,p:INK,head:'beard',near:[72,-196],far:[60,-180]});path('M-44,2L-40,-74L40,-74L34,2Z',DM,K,2);line([[56,-128],[150,-300]],LT,4);line([[150,-300],[154,-60]],WH,2.4);at(154,-42,1.4,()=>{g.rotate(-1.57);fishy(C,1.3)})}); // the angler
 F(934,1,{p:{...INK,wr:1},head:'young',near:[62,-232],far:[36,-180]});at(976,GR-214*q,.7,lyre);                                       // music
 F(1052,-1,{head:'old',near:[62,-236],far:[36,-180],farItem:roll});                                                                  // Socrates
 at(1160,GR,1.15,()=>{path('M10,-30L30,-60L34,-64L36,-57L45,-54L53,-43L48,-39L38,-43L31,-16Z',C);path('M-34,-26C-20,-34 10,-32 26,-32L31,-16C14,-13 0,-14 -26,-13C-36,-12 -38,-20 -34,-26Z',C);line([[42,-50],[43,-50]],K,2.4);for(let i=0;i<6;i++)line([[27-i*3.4,-55+i*5],[22-i*3.4,-57+i*5]],DM,3);for(const x of[-28,-18,14,24])line([[x,-16],[x-2,1]],C,4);path('M-34,-24Q-46,-18 -44,0',0,DM,4)});
 F(1262,1,{p:{...INK,h:WH,hl:K,o:K},near:[24,-160],far:[36,-180]});                                                                   // Theodorus
 N(30,x=>path(`M${x-19},545L${x},488L${x+19},545Z`,C));band(546,5,C);band(580,20,C);                                                  // rays, foot
 return cv.toDataURL('image/png')};
'''
s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
threading.Thread(target=http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(Q, directory=R)).serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); pg = b.new_context(reduced_motion='reduce').new_page()
    js = open(os.path.join(R, 'js/vase-sophist.js'), encoding='utf8').read(); i = js.rindex('})();')
    pg.route('**/js/vase-sophist.js*', lambda r: r.fulfill(body=js[:i] + SKIN + js[i:], content_type='text/javascript; charset=utf-8'))
    pg.goto(f'http://127.0.0.1:{port}/vase/sophist.html'); pg.wait_for_function('window.skin', timeout=20000)
    im = Image.open(io.BytesIO(base64.b64decode(pg.evaluate('skin()').split(',')[1]))).convert('RGB')
    im.save(os.path.join(R, 'img/vase/sophist.webp'), quality=82, method=6); im.save('/tmp/skin.png')
