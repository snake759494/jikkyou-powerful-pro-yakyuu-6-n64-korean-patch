"""pen.py in out 이름 초 날짜 : 페넌트 일정 메뉴에서 끝까지 일정 넘기기를 켠 뒤 날짜를 바꿔 자동 진행. 날짜=4월1일부터 0. 입력이 필요해 멈추면 a.
날짜=- 이면 넘기기 없이 이어서"""
import sys,time; sys.path.insert(0,'tools')
from emu import *
from menu import mont
import numpy as np
a=sys.argv; e=Emu(os.environ['ROM']); e.run(1); e.load(open('out/'+a[1],'rb').read()); e.run(2)
if a[5]!='-':
    e.press('cd',3,60)
    for _ in range(300): e.press('r',3,6)
    e.press('a',3,60); e.press('left',3,20); e.press('a',3,3); e.wr(0x801ac008,int(a[5]).to_bytes(2,'big'))
t=time.time(); I=[]; n=0; p=None; same=0; log=[]
while time.time()-t<float(a[4]):
    e.run(150); n+=150; im=e.image(); s=np.asarray(im.convert('L').resize((40,30))).astype(int)
    d=int.from_bytes(e.rd(0x1ac008,2),'big')
    new=p is None or np.abs(s-p).mean()>6
    if new: I.append(im); log.append(d); same=0
    else:
        same+=1
        if same>=3: e.press('a',3,30); same=0
    p=s
[mont(I[k:k+42],'shots/pn_%s_%d.png'%(a[3],k//42),7) for k in range(0,len(I),42)]
open('out/'+a[2],'wb').write(e.save()); print(n,len(I),log); os._exit(0)
