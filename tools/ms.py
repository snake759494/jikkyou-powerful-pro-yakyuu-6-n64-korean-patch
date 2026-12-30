"""메타스프라이트(그림 배치표) 찾기: {개수,0,0} + 개수×{포인터, 플래그·폭·높이·팔레트, x,y}"""
import sys,struct; sys.path.insert(0,'tools')
import numpy as np
from tex import files
def find(f,skip=set()):
    out=[]; n=len(f)//4*4; a=np.frombuffer(f[:n],'>u4'); i=0
    c=np.where((a[:-5]>0)&(a[:-5]<400)&((a[3:-2]>>24)<=15)&((a[3:-2]>>24)>=1)&((a[3:-2]&0xffffff)<len(f)))[0]
    end=0
    for i in c:
        i=int(i)
        if i<end: continue
        k=int(a[i])
        if i+3+3*k>len(a): continue
        E=[]; sg=None
        for j in range(k):
            p,w,xy=int(a[i+3+3*j]),int(a[i+4+3*j]),int(a[i+5+3*j])
            W=w>>16&0xff; H=w>>8&0xff; fl=w>>24; P=w&0xff
            W=w>>16&0x1ff if False else W
            if (p>>24)!=(sg if sg is not None else p>>24) or not 1<=p>>24<=15 or (p&7)==1 or (p&0xffffff)>=len(f) or W==0 or H==0 or W&7 or H&7 and H not in(1,2,3,4,5,6,7): break
            sg=p>>24
            x=xy>>16; y=xy&0xffff; x-=65536*(x>32767); y-=65536*(y>32767)
            if abs(x)>1200 or abs(y)>1200: break
            E.append((p&0xffffff,fl,W,H,P,x,y))
        else:
            out.append((i*4,sg,int(a[i+1]),int(a[i+2]),E)); end=i+3+3*k
    return out
if __name__=='__main__':
    T=0
    for n,f in files().items():
        L=find(f)
        if L:
            T+=len(L); import collections
            print(n,hex(len(f)),len(L),'표',hex(L[0][0]),hex(L[-1][0]),'seg',set(l[1] for l in L),'그림',hex(min(e[0] for l in L for e in l[4])),'pal',collections.Counter(e[4] for l in L for e in l[4]).most_common(6),'fl',collections.Counter(e[1] for l in L for e in l[4]).most_common(5))
    print(T)
