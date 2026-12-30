"""hr3d.py : 파일 087 의 입체 글자(ホームラン·2ラン·3ラン·満塁)를 한글(홈런·2점·3점·만루)로. patch(d)
글자는 획(사각형)과 고리를 100x100 칸에 적고 옆면까지 만들어 F3DEX2 목록으로 묶는다. 광택은 법선(환경 맵)으로 나온다."""
import sys,struct,math; import numpy as np; sys.path.insert(0,'tools')
from m3d import dls
B=lambda x0,y0,x1,y1:('q',[(x0,y0),(x1,y0),(x1,y1),(x0,y1)])   # y 아래로
Q=lambda *p:('q',list(p))
G={'홈':[B(40,0,60,8),B(14,10,86,19),('r',50,31,19,11,9.5,4),B(42,41,58,53),B(4,52,96,61),B(16,67,84,75),B(16,75,31,92),B(69,75,84,92),B(16,92,84,100)],
 '런':[B(4,4,56,14),B(43,14,56,24),B(4,24,56,34),B(4,34,17,45),B(4,45,60,55),B(78,0,94,70),B(62,26,78,38),B(14,64,30,100),B(30,88,96,100)],
 '점':[B(6,3,58,14),Q((26,14),(39,14),(39,20),(26,20)),Q((26,18),(39,20),(18,48),(3,42)),Q((29,24),(39,16),(62,42),(49,49)),B(80,0,96,54),B(62,20,80,32),B(18,60,96,70),B(18,70,34,90),B(80,70,96,90),B(18,90,96,100)],
 '만':[B(4,4,60,15),B(4,15,19,42),B(45,15,60,42),B(4,42,60,53),B(74,0,90,72),B(90,28,100,40),B(14,64,30,100),B(30,88,92,100)],
 '루':[B(14,0,86,10),B(70,10,86,20),B(14,20,86,30),B(14,30,30,40),B(14,40,86,50),B(3,62,97,74),B(41,74,59,100)]}
def sh(v): return max(-32768,min(32767,int(round(v))))
def vert(x,y,z,n): return struct.pack('>6h4B',sh(x),sh(y),sh(z),0,0,0,n[0]&255,n[1]&255,n[2]&255,255)
def glyph(ch,x0,y1,w,h,zf=74,zb=-6):
    """x0 왼쪽, y1 위쪽(위가 큰 값). 삼각형 [(v,v,v)] (앞에서 볼 때 시계 반대 방향)"""
    P=lambda p:(x0+p[0]*w/100,y1-p[1]*h/100); T=[]
    def fn(p):   # 앞면 법선: 글자 안 자리에 따라 살짝 기울여 광택을 만든다
        return (int(round((50-p[1])*.38)),int(round((p[0]-50)*.05)),125)
    def quad(a,b,c,d): T.append((a,b,c)); T.append((a,c,d))
    def wall(p,q,s=1):   # p->q 를 따라가는 옆면(바깥 법선)
        A,C=P(p),P(q); dx,dy=C[0]-A[0],C[1]-A[1]; L=math.hypot(dx,dy) or 1; n=(int(-dy/L*118*s),int(dx/L*118*s),30)
        quad(vert(*A,zf,n),vert(*C,zf,n),vert(*C,zb,n),vert(*A,zb,n))
    for it in G[ch]:
        if it[0]=='q':
            p=it[1]; a,b,c,d=[vert(*P(q),zf,fn(q)) for q in p]
            quad(a,d,c,b); a,b,c,d=[vert(*P(q),zb,(0,0,-126)) for q in p]; quad(a,b,c,d)
            for i in range(4): wall(p[i],p[(i+1)%4])
        else:
            _,cx,cy,rx,ry,ix,iy=it; N=12
            o=[(cx+rx*math.cos(2*math.pi*k/N),cy+ry*math.sin(2*math.pi*k/N)) for k in range(N)]
            i=[(cx+ix*math.cos(2*math.pi*k/N),cy+iy*math.sin(2*math.pi*k/N)) for k in range(N)]
            for k in range(N):
                j=(k+1)%N; a,b,c,e=[vert(*P(q),zf,fn(q)) for q in (o[k],o[j],i[j],i[k])]; quad(a,e,c,b); wall(o[k],o[j]); wall(i[j],i[k])
                a,b,c,e=[vert(*P(q),zb,(0,0,-126)) for q in (o[k],o[j],i[j],i[k])]; quad(a,b,c,e)
    return T
def old(d,c,xmax):
    """원래 모델에서 숫자 부분(x<xmax) 삼각형만"""
    S=[None]*64; T=[]
    for x in c:
        if x[0]=='v':
            o=x[4]&0xffffff
            for k in range(x[2]): S[x[3]-x[2]+k]=bytes(d[o+16*k:o+16*k+16])
        elif x[0]=='t':
            for w in ((x[2],) if x[2]>>24==5 else (x[2],x[3])):
                q=tuple(S[(w>>s&255)//2] for s in (16,8,0))
                if all(struct.unpack('>h',v[:2])[0]<xmax for v in q): T.append(q)
    return T
def pack(T,base):
    """삼각형 -> (정점 바이트, 명령 바이트). 32개씩 묶음"""
    vb=b''; cb=b''; i=0
    while i<len(T):
        V=[]; ix=[]
        while i<len(T):
            new=[v for v in dict.fromkeys(T[i]) if v not in V]
            if len(V)+len(new)>32: break
            V+=new; ix.append([V.index(v)*2 for v in T[i]]); i+=1
        n=len(V); cb+=struct.pack('>II',0x01000000|n<<12|n*2,0x03000000|(base+len(vb))); vb+=b''.join(V)
        for k in range(0,len(ix),2):
            a=ix[k]; f=a[0]<<16|a[1]<<8|a[2]
            if k+1<len(ix): b=ix[k+1]; cb+=struct.pack('>II',0x06000000|f,b[0]<<16|b[1]<<8|b[2])
            else: cb+=struct.pack('>II',0x05000000|f,0)
    return vb,cb+struct.pack('>II',0xdf000000,0)
def build(d):
    L=dls(bytes(d))
    top=lambda ch,x,y0,y1,w:glyph(ch,x,y1,w,y1-y0)
    return L,[glyph('홈',-490,-53,470,337)+glyph('런',20,-53,470,337),
     old(d,L[1],-190)+top('점',-90,34,382,400),old(d,L[2],-185)+top('점',-90,34,393,400),
     glyph('만',-420,400,400,361)+glyph('루',20,400,400,361)]
def patch(d):
    """정점은 네 모델 자리(0x800~0x8f30)를 이어서 쓰고, 명령이 넘치면 만루 뒤 남는 자리로 이어 붙인다(G_DL 분기)"""
    L,M=build(d); C=[]; p=0x800
    for T in M: vb,cb=pack(T,p); assert p+len(vb)<=0x8f30,hex(p); C.append((p,vb,cb)); p+=len(vb)
    c0=L[3][0][1]; end=L[3][-1][1]+16; sp=c0+len(C[3][2]); R=[]
    d[0x800:0x8f30]=bytes(0x8730)
    for i in (3,0,1,2):
        p,vb,cb=C[i]; a=L[i][0][1]; b=L[i][-1][1]+16; d[p:p+len(vb)]=vb; R.append((i,len(vb),len(cb),b-a))
        if i==3: d[a:b]=cb+bytes(b-a-len(cb))
        elif len(cb)<=b-a: d[a:b]=cb+bytes(b-a-len(cb))
        else:
            k=b-a-8; r=cb[k:]; assert sp+len(r)<=end,R
            d[sp:sp+len(r)]=r; d[a:b]=cb[:k]+struct.pack('>II',0xde010000,0x03000000|sp); sp+=len(r)
    return R
if __name__=='__main__':
    from m3d import tris; from PIL import Image,ImageDraw
    d=bytearray(open('data/f/087.bin','rb').read()); o=bytes(d); L=dls(o)
    def sgn(T):
        import collections; C=collections.Counter()
        for q,_ in T:
            a,b,c=[p[:3] for p in q]; s=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); nz=q[0][5]; nz-=256*(nz>127)
            if abs(nz)>110 and s: C[(nz>0,s>0)]+=1
        return dict(C)
    print('원본 감김',[sgn(tris(o,L[i])) for i in range(4)])
    for i in (1,2): print(sorted({int(p[0]) for q,_ in tris(o,L[i]) for p in q})[:60])
    print(patch(d)); bad=0; N=dls(bytes(d)); print('새 감김',[sgn(tris(bytes(d),N[i])) for i in range(4)])
    bad=0
    for T in build(bytearray(o))[1]:
        for t in T:
            p=[struct.unpack('>3h',v[:6]) for v in t]; n=np.frombuffer(t[0][12:15],np.int8).astype(int); c=np.cross(np.subtract(p[1],p[0]),np.subtract(p[2],p[0])); bad+=int(c@n<0)
    print('뒤집힌 면',bad)
    m=Image.new('RGB',(1300,900)); dr=ImageDraw.Draw(m)
    for i in range(4):
        ox,oy=330+(i%2)*640,(i//2)*430+(20 if i==0 else 230)
        for q,_ in tris(bytes(d),N[i]):
            nz=q[0][5]
            if nz==126 or i in(1,2): dr.polygon([(ox+p[0]*.55,oy-p[1]*.55+(0 if i else 0)) for p in q],fill=(230,190,0),outline=(120,70,0))
    m.save('shots/z.png')
