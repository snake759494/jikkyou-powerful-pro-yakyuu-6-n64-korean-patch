"""fin.py in 이름 초 선공점 후공점 [명령] : 시합 상태에서 점수·아웃을 바꿔 끝내고 뒤 화면을 봄"""
import sys,time,faulthandler; faulthandler.dump_traceback_later(1700 if 0 else 0) if 0 else None; sys.path.insert(0,'tools')
from emu import *; from menu import mont
import numpy as np
a=sys.argv; e=Emu(os.environ['ROM']); e.run(1); e.load(open('out/'+a[1],'rb').read()); e.run(2)
for c in (a[6].split() if len(a)>6 else []): k,w=c.split(':'); e.press(k,3,int(w))
t=time.time(); I=[]; K=[]
while time.time()-t<float(a[3]):
    if 1<=e.rd(0x1aa8a8,1)[0]<=15 and e.rd(0x17a596,1)[0]<9:
        e.wr(0x801aa7fe,bytes([0,int(a[4])])); e.wr(0x8019ab0e,bytes([0,int(a[5])]))
        if e.rd(0x1aa8bb,1)[0]<2: e.wr(0x801aa8bb,b'\2')
    e.press('a',3,30); im=e.image(); z=np.asarray(im.convert('L').resize((64,48))).astype(int)
    if z.max()>9 and all(np.abs(z-p).mean()>4 for p in K[-30:]): K.append(z); I.append(im)
I=I[-84:]; mont(I,'shots/fi_%s.png'%a[2],7); os._exit(0)
