"""페넌트 대본을 라벨표 밖에서 직접 가리키는 곳. refs() -> 낱말 [(o,v)], 쌍 [(lui,addiu,v)] (v=롬 오프셋)"""
import struct, escript as S
from seg import SEG
R=open('data/orig.z64','rb').read(); a,b,c=SEG['E']; W=lambda o:struct.unpack_from('>I',R,o)[0]
T1=S.TB+4*len(S.LAB)
def refs():
    w1=[]; p1=[]
    for o in range(a,a+c,4):
        if S.A0<=o<T1: continue
        w=W(o); v=w-b+a
        if S.A0<=v<S.TB: w1.append((o,v))
        if w>>26==15:
            r=w>>16&31
            for q in range(o+4,o+0x40,4):
                x=W(q)
                if x>>26 in(9,0x23,0x25,0x21) and x>>21&31==r:
                    v=((w&0xffff)<<16)+((x&0xffff)-(0x10000 if x&0x8000 else 0))-b+a
                    if S.A0<=v<S.TB: p1.append((o,q,v,x>>26))
                    break
    return w1,p1
