"""open.py 이름 초 : 전원 켜고 아무것도 안 누른 채 4초마다 그림"""
import sys,time; sys.path.insert(0,'tools')
from emu import *; from menu import mont
e=Emu(os.environ['ROM']); t=time.time(); I=[]
while time.time()-t<float(sys.argv[2]): e.run(150); I.append(e.image())
[mont(I[k:k+42],'shots/op_%s_%d.png'%(sys.argv[1],k//42),7) for k in range(0,len(I),42)]; print(len(I)); os._exit(0)
