"""sheet.py 파일번호... : shots/sh_NNN_k.png 메타스프라이트 목록(중복 제거)"""
import sys,os,hashlib; sys.path.insert(0,'tools')
from ms import *
from PIL import Image,ImageDraw
_pal={}
def palette(n,src=None):
    f=files()[src if src is not None else n]; b=np.frombuffer(f[:0x200].ljust(512,b'\0'),'>u2').astype(int)
    P=np.stack([(b>>11&31)*8,(b>>6&31)*8,(b>>1&31)*8,(b&1)*255],1).astype(np.uint8); return P
def tile(f,e,e8=False):
    p,fl,W,H=e[:4]
    if e8:
        v=np.frombuffer(f[p:p+W*H].ljust(W*H,b'\0'),np.uint8).reshape(H,W)
        if fl&1: v=v[:,::-1]
        return v[::-1] if fl&2 else v
    b=np.frombuffer(f[p:p+W*H//2],np.uint8)
    if len(b)<W*H//2: b=np.concatenate([b,np.zeros(W*H//2-len(b),np.uint8)])
    v=np.stack([b>>4,b&15],1).reshape(H,W)
    if fl&1: v=v[:,::-1]
    if fl&2: v=v[::-1]
    return v
def canvas(f,m):
    """(색번호 배열 0~255, 불투명은 pal*16+v), 원점"""
    E=m[4]; x0=min(e[5] for e in E); y0=min(e[6] for e in E); x1=max(e[5]+e[2] for e in E); y1=max(e[6]+e[3] for e in E)
    C=np.zeros((y1-y0,x1-x0),np.int16)
    for e in E:
        v=tile(f,e,m[2]>>24==1).astype(np.int16); S=C[e[6]-y0:e[6]-y0+e[3],e[5]-x0:e[5]-x0+e[2]]; k=(v>0); S[k]=v[k]+(0 if m[2]>>24==1 else (e[4]&15)*16)
    return C,x0,y0
def render(f,m,P):
    C,_,_=canvas(f,m); R=P[C].copy(); R[C==0]=(90,90,140,255); R[...,3]=255; return Image.fromarray(R)
def main(n,palsrc=None,maxn=9999,WW=1200,HH=1100,scale=1):
    f=files()[n]; P=palette(n,palsrc); L=find(f); seen=set(); x=y=rowh=0; k=0; M=Image.new('RGB',(WW,HH),(40,40,40)); D=ImageDraw.Draw(M); out=[]
    def flush():
        nonlocal M,D,k,x,y,rowh
        p='shots/sh_%03d_%d.png'%(n,k); M.crop((0,0,WW,min(HH,y+rowh+2))).save(p); out.append(p); k+=1; M=Image.new('RGB',(WW,HH),(40,40,40)); D=ImageDraw.Draw(M); x=y=rowh=0
    for i,m in enumerate(L):
        im=render(f,m,P); h=hashlib.md5(im.tobytes()+bytes(im.size)if max(im.size)<256 else im.tobytes()).digest()
        if h in seen: continue
        seen.add(h)
        if len(im.getcolors(99999) or [0]*9)<2 : continue
        if scale!=1: im=im.resize((im.width*scale,im.height*scale),0)
        w,hh=max(im.width,20),im.height+9
        if x+w>WW: x=0; y+=rowh+2; rowh=0
        if y+hh>HH: flush()
        D.text((x,y-2),str(i),fill=(255,255,0)); M.paste(im,(x,y+9)); x+=w+3; rowh=max(rowh,hh)
    flush(); return out
if __name__=='__main__':
    for a in sys.argv[1:]:
        s=a.split(':'); print(main(int(s[0]),int(s[1]) if len(s)>1 and s[1] else None,scale=int(s[2]) if len(s)>2 else 1))
