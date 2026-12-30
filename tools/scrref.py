"""석세스 대본(파일229)을 라벨표 말고 직접 주소로 가리키는 곳 모음. refs() -> [(롬 오프셋, 종류, 옛 주소)] 종류 'w'=낱말, ('h',lui,addiu)"""
import re,struct,subprocess,sys
from seg import SEG
R=open('data/orig.z64','rb').read(); a,b,c=SEG['D']; W=lambda o:struct.unpack_from('>I',R,o)[0]
def words():
    L=[]
    for x,y in((0xefa14,0xefd5c),(0xefdd0,0xefde4),(0xf1728,0xf1b78),(0xf6788,0xf69b8)): L+=range(x,y,4)
    v=0x80230688-b+a
    while 0x80220000<=W(v)<0x80234000:
        q=W(v)-b+a
        while W(q): L.append(q); q+=4
        v+=4
    return sorted(set(L))
def pairs():
    out=[]
    for o in range(a,a+c,4):
        w=W(o)
        if w>>26==15 and 0x300<=(w&0xffff)<=0x305:
            r=w>>16&31
            for q in range(o+4,o+0x40,4):
                x=W(q)
                if x>>26==9 and x>>21&31==r and x>>16&31==r:
                    im=x&0xffff; v=((w&0xffff)<<16)+(im-0x10000 if im&0x8000 else im); out.append((o,q,v&0xffffff)); break
                if x>>26 in(15,0x23,9) and x>>16&31==r: break
    return out
def codeptrs():
    """대본 포인터로 쓰이는 lui/addiu 쌍 (lui, addiu, 옛 주소). 무조건 점프는 따라가며 sw r,0(t) 를 찾는다"""
    out=[]; TB=0x57cf0
    for o,q,v in pairs():
        if v>=TB: continue
        r=W(q)>>16&31; k=q+4; n=0; ok=False; nxt=None
        while n<16:
            w=W(k); n+=1
            if w>>26==0x2b and w>>16&31==r: ok=w&0xffff==0; break
            if (w>>26 in(9,15,0x23,0x25,0x21) and w>>16&31==r) or (w>>26==0 and w>>11&31==r and w): break
            if nxt is not None: k=nxt; nxt=None; continue
            if w>>26==2: nxt=((w&0x3ffffff)<<2|0x80000000)-b+a
            k+=4
        if ok: out.append((o,q,v))
    return out
