"""화면에 쓰인 텍스처 추출. scan(ram) -> [(ram주소,fmt,siz,w,h,pal주소,(x,y))]"""
import sys,struct,json,os
sys.path.insert(0,'tools')
import numpy as np
from PIL import Image
FD={}
def files():
    if not FD:
        for n in range(505):
            p='data/f/%03d.bin'%n
            if os.path.exists(p): FD[n]=open(p,'rb').read()
    return FD
def scan(d):
    a=np.frombuffer(d,'>u4').astype(np.int64)[:0x100000]; n=len(a); out={}
    ops=a>>24; ev=np.arange(n)%2==0
    m=ev&np.isin(ops,[0xfd,0xf0,0xf3,0xf4,0xf5,0xf2,0xe4,0xdb]); m[-1]=False
    seg=[0]*16; img=pal=load=t=None; last=-999; cur=None
    for i in np.where(m)[0]:
        i=int(i); w0,w1=int(a[i]),int(a[i+1]); op=w0>>24
        if i-last>64: img=load=t=cur=None
        if op==0xdb:
            if (w0>>16)==0xdb06 and w1<0x80800000 and (w1<0x800000 or w1>>24==0x80): seg[(w0&0xffff)//4&15]=w1&0x7fffff; last=i
            continue
        if op==0xfd:
            sg=w1>>24
            if sg==0x80: ad=w1&0x7fffff
            elif sg<16: ad=seg[sg]+(w1&0xffffff)
            else: continue
            img=(ad,w0>>21&7,w0>>19&3,(w0&0xfff)+1); last=i
        elif op==0xf0 and img: pal=img[0]
        elif op==0xf3 and img: load=img
        elif op==0xf4 and img: load=img
        elif op==0xf5: t=(w0>>21&7,w0>>19&3,w0>>9&0x1ff,w1>>24&7,w1>>20&15)
        elif op==0xf2 and load and t:
            w=((w1>>12&0xfff)-(w0>>12&0xfff))//4+1; h=((w1&0xfff)-(w0&0xfff))//4+1
            cur=(load[0],t[0],t[1],w,h,pal,t[4],t[2]); out.setdefault(cur,None); load=None
        elif op==0xe4 and cur and out.get(cur) is None: out[cur]=(int(w1>>12&0xfff)//4,int(w1&0xfff)//4)
    return out
def pic(d,k):
    addr,f,s,w,h,pal,pn,line=k; bpp=4<<s; st=line*8 or (w*bpp+63)//64*8
    if s==3: st*=2
    if w<=0 or h<=0 or w>1024 or h>1024 or addr+st*h>len(d): return None
    b=np.frombuffer(d,np.uint8,st*h,addr).reshape(h,st)
    if s==0: v=np.stack([b>>4,b&15],2).reshape(h,-1)[:,:w]
    elif s==1: v=b[:,:w]
    elif s==2: v=(b[:,0::2].astype(int)<<8|b[:,1::2])[:,:w]
    else: return Image.fromarray(b.reshape(h,-1,4)[:,:w])
    def rgba(x): x=x.astype(int); return np.stack([(x>>11&31)*8,(x>>6&31)*8,(x>>1&31)*8,(x&1)*255],-1).astype(np.uint8)
    if f==0 and s==2: return Image.fromarray(rgba(v))
    if f==2 or (f==0 and s<2):
        if pal is None: return Image.fromarray((v*(17 if s==0 else 1)).astype(np.uint8)).convert('RGBA')
        P=np.frombuffer(d[pal+(pn*32 if s==0 else 0):][:512].ljust(512,b'\0'),'>u2'); 
        return Image.fromarray(rgba(P)[(v+(pn*16 if s==0 and False else 0))])
    if f==4: g=(v*17 if s==0 else v).astype(np.uint8); return Image.fromarray(np.stack([g,g,g,np.full_like(g,255)],-1))
    if f==3:
        g=((v>>1)*36 if s==0 else (v>>4)*17 if s==1 else v>>8).astype(np.uint8); al=((v&1)*255 if s==0 else (v&15)*17 if s==1 else v&255).astype(np.uint8); return Image.fromarray(np.stack([g,g,g,al],-1))
    return None
_c={}
def where(d,addr,n):
    """RAM 내용 -> (파일,오프셋) 목록"""
    b=d[addr:addr+n]
    if not any(b): return None
    if b in _c: return _c[b]
    r=None
    for m,f in files().items():
        o=f.find(b)
        while o>=0 and o%8: o=f.find(b,o+1)
        if o>=0: r=(m,o); break
    if r is None:
        o=ROMB().find(b)
        if o>=0: r=(-1,o)
    _c[b]=r; return r
def ROMB():
    if 'r' not in _c: _c['r']=open('data/orig.z64','rb').read()[:0x340000]
    return _c['r']
DB='out/tex.json'
def add(d,tag,db):
    new=0
    for k,xy in scan(d).items():
        addr,f,s,w,h,pal,pn,line=k; st=(line*8 or (w*(4<<s)+63)//64*8)*(2 if s==3 else 1)
        if not(0<w<=1024 and 0<h<=1024): continue
        r=where(d,addr,min(st*h,4096))
        if not r: continue
        p=where(d,pal,32 if s==0 else 512) if pal is not None else None
        if pal is not None and p is None: p=where(d,pal,32)
        key='%d:%x:%d%d:%dx%d:%d'%(r[0],r[1],f,s,w,h,line)
        if key not in db: db[key]=dict(pal=p,pn=pn,xy=xy,tag=tag); new+=1
    return new
if __name__=='__main__':
    db=json.load(open(DB)) if os.path.exists(DB) else {}
    for p in sys.argv[1:]: print(p,add(open('out/%s.bin'%p,'rb').read(),p,db))
    json.dump(db,open(DB,'w')); print(len(db))
    for k in list(db)[:200]: print(k,db[k])
