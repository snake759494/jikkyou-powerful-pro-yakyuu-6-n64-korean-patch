"""타이틀(파일 244): 저작권 표시 조각을 아래로 16줄 늘려 작은 한글 제목 자막을 넣는다"""
import sys,struct; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image,ImageDraw,ImageFont
TXT='실황 파워풀 프로야구 6'
def patch(f):
    import img
    from ms import find
    T=0x10a94; n=struct.unpack_from('>I',f,T)[0]; E=[]
    for j in range(n):
        p,w,xy=struct.unpack_from('>III',f,T+12+12*j); x,y=xy>>16,xy&0xffff; E.append([p,w,x-65536*(x>32767),y])
    row=[e for e in E if e[3]==200 and (e[1]>>8&255)==16]; x0=min(e[2] for e in row); x1=max(e[2]+(e[1]>>16&255) for e in row)
    F=ImageFont.truetype('fonts/Galmuri11-Bold.ttf',12); m=Image.new('1',(x1-x0,16)); d=ImageDraw.Draw(m); d.fontmode='1'; w=int(F.getlength(TXT)); d.text((160-w//2-x0,2),TXT,font=F,fill=1)
    from build import outline
    g=outline(np.array(m)); q0=E[0]; t=np.frombuffer(bytes(f[q0[0]&0xffffff:(q0[0]&0xffffff)+512]),np.uint8); t=np.stack([t>>4,t&15],1).reshape(16,64)
    z=t==0; adj=np.zeros_like(z); adj[1:]|=z[:-1]; adj[:-1]|=z[1:]; adj[:,1:]|=z[:,:-1]; adj[:,:-1]|=z[:,1:]
    K=int(np.bincount(t[adj&~z]).argmax()); c=np.bincount(t[~z],minlength=16); c[K]=0; W=int(c.argmax())
    g=np.where(g==1,W,np.where(g==2,K,0)).astype(np.uint8); seen=0
    for j,e in enumerate(E):
        if e not in row: continue
        w=e[1]>>16&255; p=e[0]&0xffffff; old=bytes(f[p:p+w*8]); q=g[:,e[2]-x0:e[2]-x0+w]
        while len(f)&15!=8: f.append(0)
        o=len(f); f+=old+((q[:,0::2]<<4)|q[:,1::2]).astype(np.uint8).tobytes()
        struct.pack_into('>II',f,T+12+12*j,e[0]&0xff000000|o,e[1]&0xffff00ff|32<<8); seen+=w
    while len(f)&15: f.append(0)
    return seen,x0,x1,W,K,''
if __name__=='__main__':
    f=bytearray(open('data/f/244.bin','rb').read()); print(patch(f),len(f))
    from sheet import *
    m=[m for m in find(bytes(f)) if m[0]==0x10a94][0]; C,_,_=canvas(bytes(f),m); P=palette(244); R=P[C]; R[C==0]=(90,90,140,255); R[...,3]=255; Image.fromarray(R).resize((C.shape[1]*3,C.shape[0]*3),0).save('shots/b.png')
