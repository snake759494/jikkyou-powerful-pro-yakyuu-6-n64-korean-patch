"""life.py in out 이름 초 [메모리=값hex ...] : 석세스 자동 진행(주간 메뉴면 연습 고르기, 시합이면 단축). 겹치지 않는 화면만 shots/lf_이름_K.png(6x4)
환경: WIN=1 이면 시합에서 총점을 9:2로(0 선공 승, 1 후공 승), DATE=1 이면 주마다 날짜 출력"""
import sys,time; sys.path.insert(0,'tools')
from emu import *
from menu import mont
import numpy as np
i,o,nm,sec=sys.argv[1:5]
e=Emu(os.environ['ROM']); e.run(1); e.load(open('out/'+i,'rb').read()); e.run(2)
rb=lambda a:(int(e.ram[a//4])>>(24-8*(a&3)))&255
rw=lambda a:int(e.ram[a//4]); rh=lambda a:rb(a)<<8|rb(a+1)
for m in sys.argv[5:]:
    p,v=m.split('='); e.wr(0x80000000+int(p,16),bytes.fromhex(v))
ims=[]; keys=[]; K=0; t=time.time(); ld=None; nb=0; g=0; st=0; sm=0
def shot(th=2.2):
    global ims,K
    im=e.image()
    if os.environ.get('CATCH'):
        q=np.asarray(im.convert('RGB')).astype(int); n=((q[...,0]>200)&(q[...,1]>170)&(q[...,2]<60)).sum()
        if n>4000: open('out/hit.st','wb').write(e.save()); im.save('shots/hit.png'); print('잡음',n,e.frame,flush=True); os._exit(0)
    z=np.array(im.convert('L').resize((64,48))).astype(int)
    if z.max()<9: return
    if all(np.abs(z-p).mean()>th for p in keys[-40:]):
        keys.append(z); ims.append(im)
        if len(ims)==24: mont(ims,'shots/lf_%s_%d.png'%(nm,K),6); ims=[]; K+=1
while time.time()-t<float(sec):
    d=(rh(0x1a53b4),rh(0x1a53b6),rh(0x1a53b8))
    if d!=ld: print(d,e.frame,flush=True); ld=d
    sp=rw(0x232358); idle=(0x80000000<=sp<0x80400000 and rw(sp&0x7fffff)==0)
    inn=1<=rb(0x1aa8a8)<=12
    st=min(st+2,20) if idle and inn else max(0,st-1)
    if st>6: inn=False   # 시합이 끝났는데 회 값이 남은 경우
    if inn and rb(0x17a596)<9 and rb(0x17a597)<9 and os.environ.get('FAST'):
        g+=1
        if rb(0x1aa8bb)<2: e.wr(0x801aa8bb,bytes([2]))
        if rb(0x1aa8a8)<9: e.wr(0x801aa8a8,bytes([9]))
        w=os.environ.get('WIN')
        if w: v=(9,2) if w=='0' else (2,9); e.wr(0x801aa7fe,bytes([0,v[0]])); e.wr(0x8019ab0e,bytes([0,v[1]]))
    if idle and not inn:
        nb+=1
        if nb%4==3: e.press('b',3,30)
        e.press('a',3,34); shot(4); e.press('right',3,16); e.press('a',3,40); shot(4)
    else:
        nb=0; c=len(keys); e.press('a',3,22); shot(); sm=sm+1 if len(keys)==c else 0
        if sm>=12: e.press('down',3,8); e.press('down',3,8) if inn or sm%2 else 0; sm=9
if ims: mont(ims,'shots/lf_%s_%d.png'%(nm,K),6)
open('out/'+o,'wb').write(e.save()); print(nm,K,len(ims),'날짜',ld,'시합',g); os._exit(0)
