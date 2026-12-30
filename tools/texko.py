"""배치표 없는 텍스처 속 일본어 -> 한글 (목록: tr/img/tex_survey.md 1·3·4절)
  patch(n, data, load) -> bytes   n=파일 번호, data=압축 풀린 원본, load(k)=다른 파일 k의 원본(팔레트용)
  FILES = 대상 번호.  크기와 팔레트는 바꾸지 않는다.
  python tools/texko.py -> shots/tk_*.png (위=원본, 아래=한글) + 검사"""
import os,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
_R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_P={'g7':('fonts/Galmuri7.ttf',8),'g9':('fonts/Galmuri9.ttf',10),'g11':('fonts/Galmuri11.ttf',12),'g11b':('fonts/Galmuri11-Bold.ttf',12),'g14':('fonts/Galmuri14.ttf',15),
    'nr':('../NanumSquareNeo-bRg.ttf',160),'nb':('../NanumSquareNeo-cBd.ttf',160),'ne':('../NanumSquareNeo-dEb.ttf',160),'nh':('../NanumSquareNeo-eHv.ttf',160)}
_F={}
def _font(n):
    if n not in _F: p,s=_P[n]; _F[n]=ImageFont.truetype(os.path.join(_R,p),s)
    return _F[n]
# 7칸 글꼴보다 좁은 칸에 쓰는 손그림 글자
MINI={'코':['.####','....#','.####','...#.','..#..','#####'],
 '나':['#...#.','#...#.','#...##','#...#.','###.#.','....#.'],
 '미':['###.#','#.#.#','#.#.#','###.#','....#','....#'],
 '스':['..#..','..#..','.#.#.','#...#','.....','#####','.....'],
 '포':['#####','.#.#.','.#.#.','#####','..#..','#####','.....']}
def _mask(s,fn,sp=0):
    """점글꼴 한 줄 -> 여백 뺀 마스크. fn 'mini'는 MINI(없는 글자는 g7)"""
    if fn=='mini':
        G=[np.array([[c=='#' for c in r] for r in MINI[c]]) if c in MINI else _mask(c,'g7') for c in s]
        h=max(g.shape[0] for g in G); W=sum(g.shape[1] for g in G)+(len(G)-1)*(1+sp); m=np.zeros((h,W),bool); x=0
        for g in G: m[:g.shape[0],x:x+g.shape[1]]|=g; x+=g.shape[1]+1+sp
        return m
    f=_font(fn); im=Image.new('1',(len(s)*20+20,40)); d=ImageDraw.Draw(im); d.fontmode='1'; x=4
    for c in s: d.text((x,8),c,font=f,fill=1); x+=int(round(f.getlength(c)))+sp
    m=np.array(im); ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]; return m[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
def _big(s,fn,gap=0.):
    """굵은 글꼴 한 줄을 크게 -> 여백 뺀 0..1 배열. gap=글자 사이 추가(글자 크기 비율)"""
    f=_font(fn); S=f.size; im=Image.new('L',(int((len(s)+1)*S*1.4),S*2)); d=ImageDraw.Draw(im); x=S/4
    for c in s: d.text((x,S//4),c,font=f,fill=255); x+=(S*.3 if c==' ' else f.getlength(c))+gap*S
    a=np.array(im); ys=np.where(a.any(1))[0]; xs=np.where(a.any(0))[0]; return im.crop((int(xs[0]),int(ys[0]),int(xs[-1])+1,int(ys[-1])+1))
def _cov(s,fn,w,h,gap=0.,slant=0.):
    im=_big(s,fn,gap)
    if slant:
        k=slant*h/im.height*im.width/w; ex=int(k*im.height)   # 결과에서 slant 칸 기울기
        im=im.transform((im.width+ex,im.height),Image.AFFINE,(1,k,-ex,0,1,0),Image.BILINEAR)
    c=np.asarray(im.resize((w,h),Image.BOX)).astype(float)/255; return np.clip((c-.5)*1.25+.5,0,1)
class Tex:
    """한 텍스처(위아래 바로 세운 색번호 배열 a)"""
    def __init__(s,a,pal): s.a=a.copy(); s.o=a.copy(); s.p=pal; s.use=np.array([i for i in np.unique(a) if pal[i,3]]); s.fg=None
    def near(s,rgb):
        d=((s.p[s.use,:3].astype(int)-np.asarray(rgb).reshape(-1,1,3))**2*[3,6,1]).sum(-1); return s.use[d.argmin(1)]
    def rgb(s,i): return s.p[i,:3].astype(float)
    def col(s,c): return s.rgb(s.fg) if c is None else np.array([int(c[i:i+2],16) for i in(0,2,4)],float)
    def E(s,x0,y0,x1,y1,ref=None):
        """글자 지우기(끝 칸 포함). ref=None 영역에서 가장 많은 색, 숫자=그 세로줄의 색을 줄마다"""
        r=s.a[y0:y1+1,x0:x1+1]; v,n=np.unique(r,return_counts=True); bg=v[n.argmax()]
        D=np.abs(s.p[v,:3].astype(int)-s.p[bg,:3]).sum(1)*(s.p[v,3]>0); ok=D>=.72*D.max(); s.fg=v[ok][n[ok].argmax()]
        r[:]=bg if ref is None else s.a[y0:y1+1,ref][:,None]
    def put(s,m,x,y,c):
        for yy,xx in zip(*np.where(m)):
            if 0<=y+yy<s.a.shape[0] and 0<=x+xx<s.a.shape[1]: s.a[y+yy,x+xx]=c
    def T(s,t,fn,x,y,c=None,sh=None,sp=0,cx=None):
        """점글꼴. x,y=글자 왼쪽 위(cx=(왼,오른) 이면 그 사이 가운데). sh=[(dx,dy,색)]"""
        m=_mask(t,fn,sp); 
        if cx: x=cx[0]+(cx[1]-cx[0]+1-m.shape[1])//2
        for dx,dy,k in sh or []: s.put(m,x+dx,y+dy,s.near(s.col(k))[0])
        s.put(m,x,y,s.near(s.col(c))[0])
    def A(s,t,fn,x0,y0,x1,y1,c=None,gap=0.,slant=0.,sh=None):
        """굵은 글꼴을 칸에 꼭 맞게, 번짐은 바탕과 섞어서"""
        k=_cov(t,fn,x1-x0+1,y1-y0+1,gap,slant)
        for dx,dy,q in sh or []: s.mix(k,x0+dx,y0+dy,s.col(q))
        s.mix(k,x0,y0,s.col(c))
    def mix(s,k,x,y,c):
        h,w=k.shape; r=s.a[y:y+h,x:x+w]; k=k[:r.shape[0],:r.shape[1]]
        v=s.rgb(r)*(1-k[...,None])+c*k[...,None]; q=s.near(v.reshape(-1,3)).reshape(k.shape); r[k>.08]=q[k>.08]
    def M(s,x0,y0,x1,y1,dx,ref=None):
        """영문 덩어리를 옆으로 옮김"""
        b=s.a[y0:y1+1,x0:x1+1].copy(); f=s.fg; s.E(x0,y0,x1,y1,ref); s.a[y0:y1+1,x0+dx:x1+dx+1]=b; s.fg=f if f is not None else s.fg
    def V(s,t,fn,cx,ys,c=None,halo=None):
        """세로쓰기: 글자마다 위쪽 y"""
        for ch,y in zip(t,ys):
            m=_mask(ch,fn); x=cx[0]+(cx[1]-cx[0]+1-m.shape[1])//2
            if halo: 
                for dx,dy in((0,1),(0,-1),(1,0),(-1,0)): s.put(m,x+dx,y+dy,s.near(s.col(halo))[0])
        for ch,y in zip(t,ys):
            m=_mask(ch,fn); s.put(m,cx[0]+(cx[1]-cx[0]+1-m.shape[1])//2,y,s.near(s.col(c))[0])

def _mascot(t):   # 45:0x3190 세로 パワスポ 가 인형 오른쪽 끝을 덮고 있어 그 줄을 이어 그린다
    a,o=t.a,t.o; K=o[0,31]
    a[:7,22:]=K; a[7:63,24:]=K; a[7,22:]=K
    for y in range(8,11): a[y,20:22]=o[y,19]; a[y,22]=o[7,21]; a[y,23]=K
    for y in range(11,16): a[y,20:23]=o[y,19]; a[y,23]=o[14,23] if y>12 else o[7,21]
    a[19:22,20:23]=o[18,21]; a[19:22,23]=o[18,23]
    a[22,20:23]=o[21,19]; a[23,21:23]=o[23,20]; a[24,21:23]=o[24,20]; a[25,20:23]=o[26,20]; a[26,21]=o[26,20]
    a[29:31,22]=o[31,22]; a[29:32,23]=K; a[33:63,22:]=K; a[34:63,21]=K; a[51:54,20]=K; a[55:58,20]=o[54,20]; a[58:63,20]=K
    t.V('파워스포','g11',(20,30),(4,19,34,49),'ffffff',halo='282828')

F404,F410,F405,F406,F408,F407,F400,F402,F409,F401,F403,F411=404,410,405,406,408,407,400,402,409,401,403,411
# (파일, 오프셋, bpp, 폭, 높이, 팔레트 파일, 팔레트 오프셋, 그리기)
def _b(t,fn,x0,y0,x1,y1,**k):   # 응원 현수막: 전체 지우고 굵은 글씨
    def f(T): h,w=T.a.shape; T.E(0,0,w-1,h-1); T.A(t,fn,x0,y0,x1,y1,**k)
    return f
def _s(*ops):
    def f(T):
        for o in ops: getattr(T,o[0])(*[v for v in o[1:] if not isinstance(v,dict)],**(o[-1] if isinstance(o[-1],dict) else {}))
    return f
L=[
(3,0x780,4,32,16,F404,0x20,_s(('E',2,1,30,9),('T','코나미','g7',5,2))),
(3,0x1080,4,64,16,F404,0x660,_b('가자 가자!','nh',2,1,61,14)),
(3,0x1280,4,64,16,F404,0x6A0,_b('힘내라!','ne',3,1,60,14,slant=.12)),
(3,0x2708,4,64,16,F404,0x2C0,_s(('E',47,1,61,6),('M',34,1,46,6,7))),
(3,0x2908,4,64,32,F404,0x700,_s(('E',6,14,57,29),('T','파워스포','g11b',0,16,{'cx':(0,63)}))),
(3,0x4288,4,64,16,F404,0x600,_s(('E',25,3,61,13),('T','야구하자','g7',0,5,{'cx':(24,62)}))),
(3,0x5D88,4,128,16,F404,0x200,_s(('E',18,2,109,13),('T','다이아몬드 헤드','g11',0,2,{'cx':(17,110)}))),
(41,0x0,4,64,16,F410,0x740,_s(('E',10,3,52,12),('T','마이즈루','g9',0,3,{'cx':(9,53)}))),
(41,0x1B70,4,64,16,F410,0x6A0,_b('꽂아 넣어!','ne',2,1,61,14)),
(41,0x1D70,4,64,16,F410,0x6A0,_b('해치워라!','ne',3,1,60,14)),
(41,0x3DD8,8,64,27,F410,0x800,_s(('E',1,17,34,26,0),('T','파워화재','g7',2,19,'ffffff'))),
(43,0x0,4,64,16,F405,0x120,_b('날려 버려!!','nh',3,1,60,13)),
(43,0x780,4,64,32,F405,0x460,_s(('E',1,17,63,29),('T','파워풀','g7',4,21),('T','실황생명','g7',32,21))),
(43,0x2F40,4,64,32,F405,0x580,_s(('E',38,6,60,16,2),('M',9,6,37,16,-3,2),('T','비디오','g7',36,8,{'sh':[(1,1,'1a4a6a')]}))),
(43,0x5B78,8,64,16,F405,0x800,_s(('E',44,4,61,11),('T','코나미','mini',44,5,'ffffff'))),
(43,0x8328,4,32,32,F405,0x740,_s(('E',5,0,31,12),('T','미용실','g7',0,3,'ffffff',{'cx':(6,30)}))),
(44,0x3908,4,64,16,F406,0xA0,_s(('E',1,2,28,13),('T','코나미','g9',0,4,{'cx':(1,28),'sp':-1}))),
(44,0x56D8,8,48,24,F406,0x600,_s(('E',26,12,46,21),('T','오사카','g7',24,13,'983000'))),
(44,0x65D8,4,48,16,F406,0xA00,_b('가라!!','ne',4,1,43,14,slant=.12)),
(44,0x6758,4,48,16,F406,0xA20,_b('싸워라!','ne',3,1,44,14)),
(45,0x1C90,4,64,32,F408,0x2C0,_s(('E',1,14,45,31),('T','코나미스포츠','g9',2,18))),
(45,0x3190,8,32,64,F408,0xE00,_mascot),
(45,0x6690,4,64,16,F408,0x6A0,_b('불타라!','ne',3,1,60,14)),
(45,0x6890,4,48,16,F408,0x6C0,_b('투혼','nh',7,1,40,14,gap=.3)),
(46,0xE80,4,64,16,F407,0x540,_s(('E',6,3,46,12),('T','코나미은행','g7',6,4))),
(46,0x1080,4,64,16,F407,0x540,_s(('E',18,4,62,13),('T','힘내자 고베','g7',0,5,{'cx':(18,62)}))),
(46,0x3400,4,64,16,F407,0x720,_b('날려 버려!','ne',2,1,61,14)),
(46,0x3600,4,64,16,F407,0x740,_b('쳐라! 쳐라!','nb',2,2,61,13,slant=.12)),
(47,0x20E0,4,48,16,F400,0x4E0,_b('쳐라!','nh',4,1,43,14,slant=.12)),
(47,0x2260,4,64,16,F400,0x500,_b('가자 가자!','ne',2,1,61,14)),
(47,0x4260,4,64,28,F400,0x440,_s(('E',3,3,53,14),('T','코나미산업','g9',3,4,'ffffff',{'sh':[(1,1,'604038')]}))),
(48,0x3900,4,64,32,F402,0x840,_s(('E',33,9,62,27),('T','코나미','g7',0,10,{'cx':(33,62)}),('T','스포츠','g7',0,19,{'cx':(33,62)}))),
(48,0x4700,4,64,32,F402,0x840,_s(('E',1,9,30,27),('T','파워','g7',0,11,{'cx':(1,30)}),('T','프로6','g7',0,20,{'cx':(1,30)}),('E',34,8,61,18),('T','실황','g9',0,9,{'cx':(33,62)}))),
(48,0x5040,4,64,16,F402,0x8A0,_b('날려 버려!','nh',2,1,61,14)),
(48,0x5240,4,64,16,F402,0x8C0,_b('가라! 가라!','ne',3,1,60,14)),
(50,0x2750,4,64,16,F409,0x640,_b('날려 버려','ne',3,2,60,13)),
(50,0x2950,4,64,16,F409,0x660,_b('투 혼','nh',5,1,56,14,gap=.3)),
(50,0x7890,4,64,32,F409,0xBC0,_s(('E',3,2,29,12),('T','파워스포','mini',3,4))),
(51,0x1B00,4,64,32,F401,0x1A0,_s(('E',1,17,40,29),('T','파워프로6','g9',2,18))),
(51,0x4280,4,32,16,F401,0x160,_s(('E',0,1,23,15,28),('T','금연','g11',1,2))),
(51,0x6F40,8,64,32,F401,0xE00,_s(('E',5,1,18,30),('V','파워스포','g7',(4,19),(1,9,17,24),'0020ff'))),
(51,0x7B40,4,64,16,F401,0x800,_b('힘내라','nb',4,1,59,14)),
(51,0x7D40,4,64,16,F401,0x820,_b('근성이다!','nb',3,1,60,14,slant=.1)),
(53,0xDC0,4,64,16,F403,0x2C0,_s(('E',1,5,62,13),('T','다이아몬드 헤드','g7',3,6))),
(53,0xFC0,4,64,16,F403,0x2C0,_s(('E',1,5,32,13),('T','파워스포','g7',2,6,'9cc89c'))),
(53,0x1900,8,64,16,F403,0x800,_s(('E',34,2,61,8),('T','파워풀','g7',36,2))),
(53,0x1D00,8,64,26,F403,0x800,_s(('E',33,11,62,18),('T','파워스포','mini',0,11,'5a6eff',{'cx':(33,62)}))),
(53,0x3C80,4,64,16,F403,0x2A0,_s(('E',35,3,61,13),('M',6,3,34,13,-1),('T','오사카','g7',36,5))),
(53,0x62C0,4,64,16,F403,0x780,_b('불타라!','ne',3,1,60,14,slant=.1,c='ff5a29')),
(53,0x64C0,4,64,16,F403,0x7A0,_b('투 혼','ne',6,1,55,14,gap=.3)),
(54,0x3AC0,8,64,32,F411,0x400,_s(('E',1,4,30,12),('T','파워스포','mini',0,5,'d0d0d0',{'cx':(1,30)}))),
(54,0x5E00,4,32,48,F411,0x180,_s(('E',4,1,19,46),('V','코나미신문','g7',(4,19),(3,12,21,30,39)))),
(55,0x4A0,4,128,16,F405,0xA80,_s(('E',17,2,111,13),('T','한신 고시엔 구장','g11b',0,2,'ffffff',{'cx':(16,111),'sh':[(1,1,'10402a')]}))),
(100,0x2130,4,16,19,100,0x300,_s(('E',1,1,14,16),('T','7','g7',6,1,'000000'),('T','입구','g7',1,9,'000000',{'sp':-1}))),
]

def _pal(b,off,n):
    v=np.frombuffer(b[off:off+2*n],'>u2').astype(int); f=lambda s:(v>>s&31)*255//31
    return np.vstack([np.stack([f(11),f(6),f(1),(v&1)*255],1),np.zeros((256-n,4),int)])
def _get(d,off,bpp,w,h):
    a=np.frombuffer(bytes(d),np.uint8,w*h*bpp//8,off)
    return (a if bpp==8 else np.stack([a>>4,a&15],1)).reshape(h,w).copy()
def _set(d,off,bpp,a):
    a=a.reshape(-1).astype(np.uint8); b=(a if bpp==8 else a[0::2]<<4|a[1::2]).tobytes(); d[off:off+len(b)]=b
def _strip(d,offs,w,h,pal):   # 옆으로 이어진 4bpp 뒤집힌 텍스처들
    return Tex(np.hstack([_get(d,o,4,q,h)[::-1] for o,q in zip(offs,w)]),pal)
def _unstrip(d,t,offs,w):
    x=0
    for o,q in zip(offs,w): _set(d,o,4,t.a[::-1,x:x+q]); x+=q

S100=((0x31B0,0x1678,0x1A38,0x2DF0),(64,)*4); S55=((0,0x1E20,0x1D60),(48,48,32))
def _f100(d,load):   # 정면 간판 네 장: 세로 줄무늬 바탕을 줄마다 두 칸 주기로 되살리고 글자
    t=_strip(d,*S100,30,_pal(d,0x280,16)); a=t.a
    for i in range(4):
        r=a[:,i*64:i*64+64]
        for y in range(5,25):
            for k in(0,1): c=r[y,k::2]; r[y,k::2]=np.bincount(c[c>=8]).argmax()
    for i,c in enumerate('메이지진구야구장'):
        m=np.asarray(_big(c,'ne').resize((19,18),Image.BOX))>118; X=int(round(27+i*(203-19)/7))
        for yy,xx in zip(*np.where(m)): 
            a[6+yy+1,X+xx+1]=7 if X+xx+1<128 else 6
        t.put(m,X,6,2)
    _unstrip(d,t,*S100)
def _f55(d,load):   # 한 글자씩 매단 간판 (18칸 간격)
    t=_strip(d,*S55,12,_pal(load(405),0x4A0,16)); t.use=np.arange(2,16)
    for i,c in enumerate('한신고시엔구장'):
        x=i*18-(i>2)                                 # 칸 폭 12, 테두리(회색)는 남김
        l,r=(1 if i in(3,4) else 0),(9 if i==2 else 10 if i==6 else 11); t.a[:,x+l:x+r+1]=2
        t.A(c,'nh',x+1,1,x+(9 if i==2 else 10),10,'c51010')
    _unstrip(d,t,*S55)

def _f22(d,load):   # 손글씨 세로 파워프로
    m=np.frombuffer(load(22),'>u2',128,0x7600).reshape(8,16)[:,:4]&0xfff; T=np.zeros((256,128),np.uint8)
    for r in range(8):
        for c in range(4): T[r*32:r*32+32,c*32:c*32+32]=_get(d,int(m[r,c])*512+512,4,32,32)
    q=T[8:232,16:88]; bg=q[2,2]; q[q==1]=bg; Z=4
    im=Image.new('L',(72*Z,224*Z)); D=ImageDraw.Draw(im)
    for P in STROKE:
        P=[(x*Z,y*Z) for x,y in P]; D.line(P,fill=255,width=int(5.2*Z),joint='curve')
        for x,y in P: D.ellipse((x-2.6*Z,y-2.6*Z,x+2.6*Z,y+2.6*Z),fill=255)
    q[np.asarray(im.resize((72,224),Image.BOX))>127]=1
    seen={}
    for r in range(8):
        for c in range(4):
            k=int(m[r,c]); 
            if (T[r*32:r*32+32,c*32:c*32+32]!=_get(load(22),k*512+512,4,32,32)).any(): q1=T[r*32:r*32+32,c*32:c*32+32].tobytes(); assert seen.setdefault(k,q1)==q1; _set(d,k*512+512,4,T[r*32:r*32+32,c*32:c*32+32])
import math
def _ring(cx,cy,rx,ry,a0=-100,n=20): return [(cx+rx*math.cos(math.radians(a0+i*360/n)),cy+ry*math.sin(math.radians(a0+i*360/n))) for i in range(n+1)]
# 타일 15번은 두 자리(x 48.., y 24..55 / 120..151)에 함께 쓰이므로 그 두 칸은 비워 둔다
STROKE=[ # x 0..71, y 0..223
 [(6,15),(31,11)],[(13,17),(14,35)],[(25,14),(24,34)],[(5,39),(31,34)],[(41,5),(39,50)],[(41,26),(45,26)],            # 파
 _ring(24,70,12,8.5),[(6,88),(44,84)],[(26,87),(25,107)],[(42,97),(56,95)],[(58,61),(56,110)],                        # 워
 [(10,126),(44,121)],[(19,127),(21,143)],[(35,124),(33,142)],[(10,148),(44,143)],[(6,163),(64,157)],                  # 프
 [(15,177),(54,173),(53,185),(17,188),(18,200),(57,196)],[(36,200),(35,213)],[(7,217),(66,212)]]                       # 로

T111=((0,((0x11,0x12,0x13,0x14),(0xf,0xe,0xd,0xc))),(24,((0x14,0x13,0x12,0x11),(0xc,0xb,0xa,9))))
def _f111(d,load):   # 연한 로고. 색번호: 초록 1-4, 분홍 5-8, 파랑 9-12 (연함->진함)
    for b,R in T111:
        o=lambda r,c:0x60+(b+R[r][c])*512
        A=np.vstack([np.hstack([_get(d,o(r,c),4,32,32) for c in range(4)]) for r in range(2)]); bg=A[0,0]
        K=np.zeros(A.shape,bool); K[:,:95]=1; K[:,95:98]=(A[:,95:98]>=5)&(A[:,95:98]<=8); A[K]=bg
        for ch,x0,y0,x1,y1,fill,mid,edge in(('파',10,17,33,55,5,7,8),('워',34,20,53,56,1,3,4),('프',54,18,73,55,9,11,12),('로',75,22,94,55,6,7,8)):
            m=np.zeros(A.shape,bool); m[y0:y1+1,x0:x1+1]=_cov(ch,'nh',x1-x0+1,y1-y0+1)>.5
            p=np.pad(m,1); inn=p[1:-1,1:-1]&p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:]
            A[m]=edge; A[inn]=fill
        for r in range(2):
            for c in range(4): _set(d,o(r,c),4,A[r*32:r*32+32,c*32:c*32+32])

def _inpaint(t,x0,y0,x1,y1,lum):
    """어두운 글자 칸을 가까운 밝은 칸(세로 우선) 색으로"""
    q=t.p[t.a,:3].sum(-1)/3; B=[(y,x) for y in range(y0,y1+1) for x in range(x0,x1+1) if q[y,x]>=lum]; o=t.a.copy()
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):
            if q[y,x]<lum: t.a[y,x]=o[min(B,key=lambda b:(b[0]-y)**2+6*(b[1]-x)**2)]
G154=((('###.','#.#.','#.##','#.#.','###.'),61,41),(('#.#',)*5,65,40),      # 메
 (('.##.','#..#','#..#','#..#','#..#','.##.'),70,39),(('#',)*6,75,38),          # 이
 (('#####','..#..','..#..','.#.#.','#...#'),79,37),(('#',)*7,85,36),            # 지
 ('진',88,35),('구',96,34))
def _bg(n,d,load):   # 석세스 배경 160x96
    o=lambda i:i*1024
    t=Tex(np.vstack([np.hstack([_get(d,o(r*5+c),8,32,32) for c in range(5)]) for r in range(3)]),_pal(d,0x3C00,256))
    if n==171:
        _inpaint(t,114,53,120,86,120); t.V('열혈대학','g7',(113,121),(54,62,70,78),'3a2408')
    elif n==173:
        _inpaint(t,14,8,19,46,120); t.V('붓치기리','g7',(13,20),(9,19,29,38),'1a1010')
    elif n==177:
        t.a[45:77,130:137]=t.a[45,130]; t.V('파워풀대','g7',(129,137),(46,54,62,70),'202820')
    elif n==154:
        W=t.near((255,255,255))[0]
        for x in range(54,103):
            u=41-sum(x>=q for q in(56,61,65,70,75,79,84,89,93,98)); v=48-sum(x>=q for q in(58,66,74,82,90,97))  # 위·아래 테두리 줄
            t.a[u+1:v,x]=W
        # 간판이 기울고 왼쪽이 낮아서 부품마다 자리를 정함
        for g,x,y in G154: t.put(np.array([[c=='#' for c in r] for r in g]) if isinstance(g,tuple) else _mask(g,'g7'),x,y,0x6B)
    elif n==225:
        t.use=np.unique(t.a[7:23,8:58]); t.E(8,7,47,22); t.A('파워프로','ne',8,9,46,21,'9cacff')
    for i in range(15): _set(d,o(i),8,t.a[i//5*32:i//5*32+32,i%5*32:i%5*32+32])
FN={22:_f22,111:_f111,55:_f55,100:_f100,**{n:(lambda d,load,n=n:_bg(n,d,load)) for n in(154,171,173,177,225)}}
FILES=sorted({e[0] for e in L}|set(FN))
def patch(n,data,load):
    d=bytearray(data)
    for f,off,bpp,w,h,pf,po,fn in L:
        if f!=n: continue
        t=Tex(_get(d,off,bpp,w,h)[::-1],_pal(data if pf==n else load(pf),po,256 if bpp==8 else 16)); fn(t); _set(d,off,bpp,t.a[::-1])
    if n in FN: FN[n](d,load)
    assert len(d)==len(data); return bytes(d)

def _main():
    load=lambda k:open(os.path.join(_R,'data/f/%03d.bin'%k),'rb').read(); ft=ImageFont.truetype(os.path.join(_R,'fonts/Galmuri11.ttf'),12)
    N={n:patch(n,load(n),load) for n in FILES}; cells=[]
    def img(a,p): q=p[a]; v=q[...,:3].copy(); v[q[...,3]==0]=(255,0,255); return Image.fromarray(v.astype(np.uint8))
    def add(name,f,Z): cells.append((name,[i.resize((i.width*Z,i.height*Z),0) for i in(f(load(int(name.split(':')[0]))),f(N[int(name.split(':')[0])]))]))
    ok={n:np.zeros(len(N[n]),bool) for n in FILES}
    for n,off,bpp,w,h,pf,po,_ in L:
        ok[n][off:off+w*h*bpp//8]=1; add('%d:%X'%(n,off),lambda d:img(_get(d,off,bpp,w,h)[::-1],_pal(load(pf),po,256 if bpp==8 else 16)),7)
    for o,w in zip(*S100): ok[100][o:o+960]=1
    for o,w in zip(*S55): ok[55][o:o+w*6]=1
    add('55:0',lambda d:img(_strip(d,*S55,12,_pal(load(405),0x4A0,16)).a,_pal(load(405),0x4A0,16)),7)
    add('100:31B0',lambda d:img(_strip(d,*S100,30,_pal(d,0x280,16)).a,_pal(d,0x280,16)),5)
    def p22(d): m=np.frombuffer(d,'>u2',128,0x7600).reshape(8,16)&0xfff; return img(np.vstack([np.hstack([_get(d,int(m[r,c])*512+512,4,32,32) for c in range(4)]) for r in range(8)]),_pal(d,0,16))
    add('22:0',p22,3); ok[22][0x200:0x7600]=1
    for b,R in T111:
        P=_pal(load(111),0,16); add('111:%d'%b,lambda d:img(np.vstack([np.hstack([_get(d,0x60+(b+R[r][c])*512,4,32,32) for c in range(4)]) for r in range(2)]),P),5)
        for r in R:
            for c in r: ok[111][0x60+(b+c)*512:0x60+(b+c+1)*512]=1
    for n,(x0,y0,x1,y1) in((154,(46,24,112,56)),(171,(100,36,132,94)),(173,(4,0,36,56)),(177,(118,38,146,84)),(225,(0,0,64,28))):
        ok[n][:0x3C00]=1
        add('%d:bg'%n,lambda d:img(np.vstack([np.hstack([_get(d,(r*5+c)*1024,8,32,32) for c in range(5)]) for r in range(3)])[y0:y1,x0:x1],_pal(d,0x3C00,256)),8)
    for n in FILES:
        a,b=(np.frombuffer(q,np.uint8) for q in(load(n),N[n])); assert len(a)==len(b) and not ((a!=b)&~ok[n]).any(),n
    print('검사 통과: 파일 %d개, 텍스처 묶음 %d개'%(len(FILES),len(cells)))
    x=y=rh=pg=0; W,H=1840,1500; S=Image.new('RGB',(W,H),(40,40,40))
    for name,(a,b) in cells+[(None,(None,None))]:
        if name:
            h=a.height*2+22
            if x+a.width>W: x=0; y+=rh; rh=0
        if not name or y+h>H: S.crop((0,0,W,y+rh)).save(os.path.join(_R,'shots/tk_%d.png'%pg)); pg+=1; S=Image.new('RGB',(W,H),(40,40,40)); x=y=rh=0
        if name: ImageDraw.Draw(S).text((x,y),name,font=ft,fill=(255,255,255)); S.paste(a,(x,y+14)); S.paste(b,(x,y+17+a.height)); x+=a.width+10; rh=max(rh,h+4)
if __name__=='__main__': _main()
