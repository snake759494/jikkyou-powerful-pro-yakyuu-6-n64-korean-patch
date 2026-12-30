"""파워프로4(N64) 그래픽 압축. 파일 = 스트림들. 스트림 머리 4바이트: 상위 4비트=면수-1, 나머지=크기(머리 포함)"""
import struct
FT=0xbea00
def entry(rom,n):
    a,b=struct.unpack_from('>II',rom,FT+8*n); return a&0x7fffffff,b,a>>31
def dec(b,trace=None):
    p=0; out=bytearray()
    while p<len(b):
        if len(b)-p<4: break
        h=struct.unpack_from('>I',b,p)[0]
        if h==0: break
        planes=(h>>28)+1; base=len(out); ends=[]
        for k in range(planes):
            size=struct.unpack_from('>I',b,p)[0]&0xfffffff; end=p+size; q=p+4; w=base+k
            def put(v):
                nonlocal w
                if w>=len(out): out.extend(bytes(w+1-len(out)))
                out[w]=v; w+=planes
            while q<end:
                c=b[q]; q+=1
                if c<0x80:
                    d=((c&3)<<8)|b[q]; q+=1
                    for _ in range((c>>2)+2): put(out[w-d*planes] if d else 0)
                elif c<0xa0:
                    for _ in range(c&31): put(b[q]); q+=1
                elif c<0xe0:
                    for _ in range((c&31)+2): put(b[q])
                    q+=1
                elif c<0xff:
                    for _ in range((c&31)+2): put(0)
                else:
                    for _ in range(b[q]+2): put(0)
                    q+=1
            p=end; ends.append(w)
        if trace is not None: trace.append((base,planes,len(out)))
    return bytes(out)
def enc1(s):
    """한 면 압축(탐욕)"""
    n=len(s); o=bytearray(); lit=bytearray(); idx={}; i=0
    def flush():
        for k in range(0,len(lit),31):
            t=lit[k:k+31]; o.append(0x80|len(t)); o.extend(t)
        lit.clear()
    def add(j):
        if j+2<=n: idx.setdefault(s[j:j+2],[]).append(j)
    while i<n:
        z=1
        while i+z<n and s[i+z]==s[i] and z<257: z+=1
        bl=0;bd=0
        for j in reversed(idx.get(s[i:i+2],[])[-256:]):
            if i-j>1023: break
            l=2
            while l<33 and i+l<n and s[j+l]==s[i+l]: l+=1
            if l>bl: bl,bd=l,i-j
            if l==33: break
        if s[i]==0 and z>=2:
            m=min(z,257)
            if m>=bl:
                flush()
                if m<=32: o.append(0xe0|(m-2))
                else: o.extend((0xff,m-2))
                for j in range(i,i+m): add(j)
                i+=m; continue
        m=min(z,65)
        if s[i]!=0 and m>=3 and m>=bl:
            flush(); o.extend((0xa0+(m-2),s[i]))
            for j in range(i,i+m): add(j)
            i+=m; continue
        if bl>=3 or (bl==2 and not lit):
            flush(); o.extend((((bl-2)<<2)|(bd>>8),bd&255))
            for j in range(i,i+bl): add(j)
            i+=bl; continue
        lit.append(s[i]); add(i); i+=1
    flush(); return bytes(o)
def enc(data,planes=1):
    out=bytearray()
    for k in range(planes):
        c=enc1(data[k::planes]); out+=struct.pack('>I',(len(c)+4)|(planes-1)<<28)+c
    return bytes(out)
if __name__=='__main__':
    import os
    r=open('data/orig.z64','rb').read(); os.makedirs('data/f',exist_ok=True)
    for n in range(1,0x84):
        a,b,c=entry(r,n)
        if not a or b<=a: print(n,'-'); continue
        t=[]; d=dec(r[a:b],t) if c else r[a:b]
        open(f'data/f/{n:03d}.bin','wb').write(d)
        print('%d:%x %x->%x p%s'%(n,a,b-a,len(d),[x[1] for x in t][:6]),end=' | ')
    d=dec(r[entry(r,19)[0]:entry(r,19)[1]]); ram=open('out/ram1.bin','rb').read()
    print('\nfont match',d[:0x2000]==ram[0x24b800:0x24d800], len(d), sum(x!=y for x,y in zip(d,ram[0x24b800:])))
    e=enc(d); print('re',hex(len(e)),dec(e)==d)
