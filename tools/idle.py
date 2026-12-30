"""idle.py in out 이름 초 [간격] : 입력 없이 돌리며 간격 프레임마다 그림(화면이 크게 바뀐 것만), 상태 저장"""
import sys,time; sys.path.insert(0,'tools')
from emu import *
from menu import mont
a=sys.argv; e=Emu(os.environ['ROM']); e.run(1); e.load(open('out/'+a[1],'rb').read()); e.run(2)
g=int(a[5]) if len(a)>5 else 1500; t=time.time(); I=[]; n=0
while time.time()-t<float(a[4]): e.run(g); n+=g; I.append(e.image())
[mont(I[k:k+24],'shots/id_%s_%d.png'%(a[3],k//24),6) for k in range(0,len(I),24)]
open('out/'+a[2],'wb').write(e.save()); print(n,len(I)); os._exit(0)
