"""play.py in.st out.st 이름 초 "명령 ..." [반복명령] : 명령을 차례로 누르고, 다 쓰면 반복명령(기본 a:25)을 되풀이.
화면이 전과 뚜렷이 다를 때만 모아 shots/pl_이름_K.png(4x4). in.st '-' = 처음부터"""
import sys,time; sys.path.insert(0,'tools')
from emu import *
from menu import mont
import numpy as np
i,o,nm,sec=sys.argv[1:5]; cmds=sys.argv[5].split() if len(sys.argv)>5 else []; rep=(sys.argv[6] if len(sys.argv)>6 else 'a:25').split()
e=Emu(os.environ.get('ROM','out/ko.z64'))
e.run(1)
if i!='-': e.load(open('out/'+i,'rb').read()); e.run(2)
hm=[1<<30,0]
def heap():
    f=int(e.ram[0x97d04//4])-int(e.ram[0x97d00//4])
    if 0<=f<hm[0]: hm[:]=[f,e.frame]
    if f<0: print('!! 메모리 넘침',f,e.frame,flush=True)
ims=[]; keys=[]; K=0; t0=time.time(); q=0; black=0; n=0
def small(im): return np.array(im.convert('L').resize((64,48))).astype(int)
def flush(f=False):
    global ims,K
    while len(ims)>=16 or (f and ims): mont(ims[:16],'shots/pl_%s_%d.png'%(nm,K),4); ims=ims[16:]; K+=1
FAST=os.environ.get('FAST'); rb=lambda a:(int(e.ram[a//4])>>(24-8*(a&3)))&255
while time.time()-t0<float(sec):
    if q<len(cmds): c=cmds[q]
    elif rep[0]=='end': break
    else: c=rep[(q-len(cmds))%len(rep)]
    q+=1
    if c[0]=='w': e.run(int(c[1:]))
    else:
        k,_,w=c.partition(':'); k,_,r=k.partition('*')
        for _ in range(int(r or 1)): e.press(k,3,int(w or 30))
    if FAST and 1<=rb(0x1aa8a8)<=12 and rb(0x1aa8bb)<2: e.wr(0x801aa8bb,bytes([2]))
    if FAST and 1<=rb(0x1aa8a8)<=12 and rb(0x17a596)<9 and rb(0x17a597)<9 and rb(0x1aa8a8)>=int(os.environ.get('INN','1')):   # 시합 단축: 9회·2아웃으로
        if rb(0x1aa8a8)<(12 if FAST=="1" else 9): e.wr(0x801aa8a8,bytes([12 if FAST=="1" else 9]))
        if FAST!='1' and int(e.ram[0])>=0: e.wr(0x801aa7da,bytes([0,int(FAST[0])]))
    if c.startswith('r:') and q<=len(cmds): continue
    heap(); im=e.image(); s=small(im); n+=1
    if s.max()<8: continue
    if q<=len(cmds) or all(np.abs(s-p).mean()>float(os.environ.get('DIF','3')) for p in keys[-12:]): keys.append(s); ims.append(im); flush()
flush(True); open('out/'+o,'wb').write(e.save()); print(nm,'명령',q,'그림',len(keys),'장',K,'프레임',e.frame,'최소 여유',hm,flush=True); os._exit(0)
