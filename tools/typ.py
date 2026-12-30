import os
"""typ.py in.st png 글자들 : 석세스 이름판에서 낱자 입력. 특수 <=B  >=R  ^=화면"""
import sys; sys.path.insert(0,'tools')
from emu import *
from menu import mont
from kbd import ROWS
import struct
def run(st,png,seq,out=None,S=0x8023235c,B=0x1104,NB=None):
    e=Emu(os.environ.get('ROM','out/ko.z64')); e.run(1); e.load(open('out/'+st,'rb').read()); e.run(3); ims=[]
    def rd():
        d=e.dump(); p=struct.unpack_from('>I',d,S&0x7fffff)[0]&0x7fffff
        n=struct.unpack_from('>6H',d,NB or p+0x7c)
        return (struct.unpack_from('>16h',d,p+B)),n
    def go(r,c):
        for _ in range(60):
            v,_n=rd(); col=v[10]; row=v[12] if col else v[11]
            if col!=c: e.press('right' if col<c else 'left',3,6)
            elif row!=r: e.press('down' if row<r else 'up',3,6)
            else: return
        raise Exception('못 감 %s'%(v,))
    go(0,0) if rd()[0][0]!=0 else None
    for ch in seq:
        if ch=='<': e.press('b',3,10)
        elif ch=='>': e.press('r',3,10)
        elif ch=='^': ims.append(e.image()); continue
        else:
            r=[i for i,x in enumerate(ROWS) if ch in x][0]; go(r,ROWS[r].index(ch)+1); e.press('a',3,10)
        print(ch,[hex(x) for x in rd()[1]],rd()[0][9])
    ims.append(e.image()); mont(ims,'shots/'+png,min(4,len(ims)))
    if out: open('out/'+out,'wb').write(e.save())
if __name__=='__main__': run(sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4] if len(sys.argv)>4 else None,NB=0x1a539c); os._exit(0)
