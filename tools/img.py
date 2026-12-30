"""그림 글자 다시 그리기. 지시서 tr/img/NNN.txt  (자세한 설명은 tr/IMG_GUIDE.md)
  python tools/img.py NNN [번호..]      -> shots/im_NNN_k.png 앞뒤 비교
  python tools/img.py zoom NNN 번호 [x0,y0,x1,y1] [pal=k] -> shots/z_NNN_i.png 좌표 눈금 확대"""
import sys,os,re; sys.path.insert(0,'tools')
from ms import find
from tex import files
import numpy as np
from collections import Counter
from PIL import Image,ImageDraw,ImageFont
FP={'g7':('Galmuri7',8),'g9':('Galmuri9',10),'g11':('Galmuri11',12),'g11b':('Galmuri11-Bold',12),'g11c':('Galmuri11-Condensed',12),'g14':('Galmuri14',15)}
_F={}
def font(n):
    if n not in _F:
        if n in FP: p,s=FP[n]; _F[n]=ImageFont.truetype('fonts/%s.ttf'%p,s)
        elif n[:3] in('g7x','g9x') or re.match(r'g\d+b?x\d$',n):
            b,k=n.split('x'); p,s=FP[b]; _F[n]=ImageFont.truetype('fonts/%s.ttf'%p,s*int(k))
        else:
            m=re.match(r'(nl|nr|nb|ne|nh|sl|sm|sb|se)(\d+)$',n); P={'nl':'NanumSquareNeo-aLt','nr':'NanumSquareNeo-bRg','nb':'NanumSquareNeo-cBd','ne':'NanumSquareNeo-dEb','nh':'NanumSquareNeo-eHv','sl':'SeoulHangangL','sm':'SeoulHangangM','sb':'SeoulHangangB','se':'SeoulHangangEB'}[m[1]]
            _F[n]=ImageFont.truetype('../%s.ttf'%P,int(m[2]))
    return _F[n]
def line(s,fn,sp=0,sw=None):
    """한 줄 글자 마스크(여백 제거: 가로만). 세로는 기준 높이 유지"""
    f=font(fn); x=0; X=[]
    for c in s:
        X.append(x); a=f.getlength(c)
        if c==' ' and sw: a=sw
        x+=int(round(a))+sp
    im=Image.new('1',(max(1,x+20),64)); d=ImageDraw.Draw(im); d.fontmode='1'
    for c,xx in zip(s,X): d.text((xx+4,8),c,font=f,fill=1)
    m=np.array(im); xs=np.where(m.any(0))[0]
    if len(xs)==0: return np.zeros((1,1),bool)
    ref=Image.new('1',(200,64)); d=ImageDraw.Draw(ref); d.fontmode='1'; d.text((4,8),'가한를',font=f,fill=1); r=np.where(np.array(ref).any(1))[0]
    ys=np.where(m.any(1))[0]; y0=min(r[0],ys[0]); y1=max(r[-1],ys[-1])
    if not any('가'<=c<='힣' for c in s): y0,y1=ys[0],ys[-1]
    return m[y0:y1+1,xs[0]:xs[-1]+1]
FL=['g7','g9','g11','g14']
def hof(fn): return line('가한를',fn).shape[0]
OFFS=sorted([(dx,dy) for dx in range(-4,5) for dy in range(-4,5) if (dx,dy)!=(0,0)],key=lambda o:(max(abs(o[0]),abs(o[1])),abs(o[0])+abs(o[1])))
def shift(m,dx,dy):
    r=np.zeros_like(m); h,w=m.shape
    r[max(0,dy):h+min(0,dy),max(0,dx):w+min(0,dx)]=m[max(0,-dy):h+min(0,-dy),max(0,-dx):w+min(0,-dx)]; return r
NOFIX=int(os.environ.get('NOFIX','0'))
def mode(v): return Counter(v.tolist()).most_common(1)[0] if len(v) else (None,0)
def analyze(R,bg,core=None,out=None):
    """R 영역 색번호, bg 마스크(True=바탕) -> K(글자 심), 고리 색 {offset:색}"""
    if core is not None: K=np.isin(R,core)&~bg
    else:
        S=~bg; K=S; peeled=0
        for step in range(3):
            B=~K; adj=np.zeros_like(K)
            for dx in(-1,0,1):
                for dy in(-1,0,1): adj|=shift(B,dx,dy)
            pad=np.ones_like(K); pad[1:-1,1:-1]=False
            L=K&(adj)
            if not L.any(): break
            c,n=mode(R[L]); rest=K&(R!=c)
            if out is not None and step<len(out): rest=K&(R!=out[step])
            elif n<0.55*L.sum() or rest.sum()<0.22*K.sum() : break
            K=rest; peeled+=1
            if out is not None and step+1>=len(out): break
        if not peeled and K.any():   # 외곽선 없음: 가장 많은 색 = 심, 나머지는 그림자·번짐
            K=S&(R==mode(R[S])[0])
    ring={}; cov=K.copy(); lastd=0; dead=0
    for o in OFFS:
        d=max(abs(o[0]),abs(o[1]))
        if d!=lastd:
            if lastd and not any(max(abs(a),abs(b))==lastd for a,b in ring): break
            lastd=d
        T=shift(K,*o)&~cov
        if not T.any(): continue
        v=np.where(bg,-1,R)[T]; c,n=mode(v)
        if c is not None and c>=0 and n>=0.5*len(v): ring[o]=int(c)
        cov|=T
    return K,ring
def rows(K):
    """글자 심의 줄 구간"""
    a=K.any(1); L=[]; s=None
    for i,v in enumerate(list(a)+[False]):
        if v and s is None: s=i
        if not v and s is not None: L.append((s,i)); s=None
    return L
def bgmask(R,opt):
    b=opt.get('bg')
    if b is None:
        e=np.concatenate([R[0],R[-1],R[:,0],R[:,-1]]); c,n=mode(e); return R==c,c
    if b=='row':
        M=np.zeros(R.shape,bool)
        for y in range(R.shape[0]): M[y]=R[y]==mode(np.concatenate([R[y,:max(2,R.shape[1]//12)],R[y,-max(2,R.shape[1]//12):]]))[0]
        return M,'row'
    v=[int(x,0) for x in b.split('+')]; return np.isin(R,v),v[0]
def redraw(C,rect,text,opt,note=''):
    """C(원본 색번호)에서 rect 안을 새 글자로 -> 바뀐 영역 배열"""
    x0,y0,x1,y1=rect; R=C[y0:y1,x0:x1].copy(); H,W=R.shape
    if opt.get('erase') is not None: text=''
    text='' if not text.strip() else text
    core=[int(v,0) for v in opt['core'].split('+')] if 'core' in opt else None
    out=[int(v,0) for v in opt['out'].split('+')] if 'out' in opt else None
    if opt.get('bg','').startswith('pat'):
        # 무늬 바탕: core/out/shadow 색만 글자로 보고, 주기 무늬로 메운다
        cols=set((core or [])+(out or [])+[int(v,0) for v in opt.get('also','').split('+') if v]); T=np.isin(R,list(cols)); bg=~T; px=int(opt['bg'][3:] or 16); N=R.copy()
        for s in sorted([(a*px,b*px) for a in range(-20,21) for b in range(-12,13) if a or b],key=lambda s:abs(s[0])+abs(s[1])*1.01):
            if not T.any(): break
            Y,X=np.where(T); yy,xx=Y+s[1]+y0,X+s[0]+x0; ok=(yy>=0)&(xx>=0)&(yy<C.shape[0])&(xx<C.shape[1]); Y,X,yy,xx=Y[ok],X[ok],yy[ok],xx[ok]
            v=C[yy,xx]; k=~np.isin(v,list(cols))&(v>0); N[Y[k],X[k]]=v[k]; T[Y[k],X[k]]=False
        base=N; bgc=None
    else:
        bg,bgc=bgmask(R,opt); base=np.zeros_like(R)
        if bgc=='row':
            for y in range(H): base[y]=mode(np.concatenate([R[y,:max(2,W//12)],R[y,-max(2,W//12):]]))[0]
        else: base[:]=bgc
        if opt.get('bg') and '+' in opt['bg']: base=np.where(bg,R,bgc)
    if 'keep' in opt:   # 그대로 둘 색
        k=np.isin(R,[int(v,0) for v in opt['keep'].split('+')]); base=np.where(k,R,base); bg=bg|k
    if not text: return base,None
    K,ring=analyze(R,bg,core,out)
    if not K.any(): raise Exception('글자를 못 찾음 '+note)
    if 'sh' in opt:   # 그림자를 직접 정했으면 자동 추정한 반대 방향(왼쪽·위) 잡음은 버린다
        sc={int(q.split(',')[2],0) for q in opt['sh'].split(';')}
        if NOFIX==0: ring={o:c for o,c in ring.items() if c not in sc or min(o)>=0 or max(abs(o[0]),abs(o[1]))<2}
        if 'shonly' in opt: ring={}
        for q in opt['sh'].split(';'):
            a,b,c=q.split(','); ring[int(a),int(b)]=int(c,0)
    if 'ol' in opt:   # 외곽선 색 직접: ol=색 또는 ol=색1,색2
        old=ring if 'sh' in opt else {}; ring={}
        for k,c in enumerate(opt['ol'].split(',')):
            for o in OFFS:
                if max(abs(o[0]),abs(o[1]))==k+1: ring[o]=int(c,0)
        for o,c in old.items(): ring.setdefault(o,c)
    # 상한 고리
    if 'ring' in opt:
        n=int(opt['ring']); ring={o:c for o,c in ring.items() if max(abs(o[0]),abs(o[1]))<=n}
    L=text.split('/'); nl=len(L); rl=rows(K); ys=np.where(K.any(1))[0]; xs=np.where(K.any(0))[0]
    if len(rl)>1:   # 잘게 끊긴 줄 합치기
        while len(rl)>nl:
            g=[rl[i+1][0]-rl[i][1] for i in range(len(rl)-1)]; i=int(np.argmin(g)); rl[i:i+2]=[(rl[i][0],rl[i+1][1])]
    if len(rl)!=nl:
        a,b=ys[0],ys[-1]+1; rl=[(a+(b-a)*i//nl,a+(b-a)*(i+1)//nl) for i in range(nl)]
    mxr=max([max(abs(o[0]),abs(o[1])) for o in ring] or [0]); lr=max([-o[0] for o in ring] or [0]); rr=max([o[0] for o in ring] or [0]); tr=max([-o[1] for o in ring] or [0]); br=max([o[1] for o in ring] or [0])
    lh=max(b-a for a,b in rl); area=K.sum(); per=sum((K&~shift(K,dx,dy)).sum() for dx,dy in((1,0),(-1,0),(0,1),(0,-1))); th=2*area/max(1,per)
    availw=W-lr-rr; sp=int(opt.get('sp',0)); 
    if 'f' in opt: cand=[opt['f']]
    else:
        bold=th>=1.45
        if lh>=16: cand=[('nh%d' if bold else 'nb%d')%s for s in range(int(lh*1.12),8,-1) if hof(('nh%d' if bold else 'nb%d')%s)<=lh]
        else: cand=[f for f in ['g14','g11b' if bold else 'g11','g11c','g9','g7'] if hof(f)<=lh+1] or ['g7']
        cand.append('g7')
    for fn in cand:
        ok=False
        for s2 in ((sp,) if ('sp' in opt) else (0,-1) if fn[0]=='g' else (0,)):
            for sw in((None,) if fn[0]!='g' else (None,4,3)):
                ms=[line(s,fn,s2,sw) for s in L]
                if 'b' in opt: ms=[np.pad(m,((0,0),(0,1)))|np.pad(m,((0,0),(1,0))) for m in ms]
                if max(m.shape[1] for m in ms)<=availw: ok=True; break
            if ok: break
        if ok: break
    warn='' if ok else '너무 넓음(%d>%d) '%(max(m.shape[1] for m in ms),availw)
    M=np.zeros((H,W),bool); al=opt.get('a','c'); dx,dy=int(opt.get('dx',0)),int(opt.get('dy',0)); Yg=np.full(H,-1.0)
    col=[]  # 줄별 심 색
    for (a,b),m in zip(rl,ms):
        kx=np.where(K[a:b].any(0))[0]; l,r=(kx[0],kx[-1]+1) if len(kx) else (xs[0],xs[-1]+1)
        if al=='l': X=l
        elif al=='r': X=r-m.shape[1]
        elif al=='m': X=(W-m.shape[1]+1)//2
        else: X=int(round((l+r-m.shape[1])/2))
        X=max(lr,min(X,W-rr-m.shape[1]))+dx; X=max(0,X); Y=int(round((a+b-m.shape[0])/2)); Y=max(min(tr,Y+0) if Y>=0 else tr,min(Y,H-br-m.shape[0])); Y=max(0,Y+dy)
        q=m[:max(0,H-Y),:max(0,W-X)]; 
        if q.shape!=m.shape: warn+='잘림 '
        M[Y:Y+q.shape[0],X:X+q.shape[1]]|=q; col.append((a,b,Y,Y+m.shape[0]))
    N=base.copy(); done=M.copy()
    for o,c in sorted(ring.items(),key=lambda t:(max(abs(t[0][0]),abs(t[0][1])),abs(t[0][0])+abs(t[0][1]))):
        T=shift(M,*o)&~done; N[T]=c; done|=T
    allc=mode(R[K])[0]
    for a,b,Y0,Y1 in col:
        rc=[mode(R[y][K[y]])[0] if K[y].any() else None for y in range(a,b)]
        rc=[c if c is not None else allc for c in rc]
        dom=[(R[y][K[y]]==c).mean() for y,c in zip(range(a,b),rc) if K[y].any()]
        if len(set(rc))<=1 or 'flat' in opt or ('grad' not in opt and np.mean(dom)<0.72): rc=[allc if len(set(rc))>1 else rc[0]]*len(rc)
        for y in range(max(0,Y0),min(H,Y1)):
            k=min(len(rc)-1,max(0,int((y-Y0+.5)*len(rc)/max(1,Y1-Y0)))); T=M[y]; N[y][T]=rc[k]
    return N,warn+'%s 심%d 고리%d 굵기%.1f 높이%d'%(fn,area,mxr,th,lh)
def b8(m): return m[2]>>24==1   # 256색(8bpp) 배치표
def compose(f,m):
    E=m[4]; x0=min(e[5] for e in E); y0=min(e[6] for e in E); x1=max(e[5]+e[2] for e in E); y1=max(e[6]+e[3] for e in E)
    C=np.zeros((y1-y0,x1-x0),np.int16); O=np.full(C.shape,-1,np.int32); A=np.zeros(C.shape,np.int32)
    for i,(p,fl,W,H,pal,x,y) in enumerate(E):
        v=untile(f,E[i],b8(m)).astype(np.int16)
        s=np.s_[y-y0:y-y0+H,x-x0:x-x0+W]; k=v>0; C[s][k]=v[k]+(0 if b8(m) else (pal&15)*16)
    return C,x0,y0
def untile(f,e,e8=False):
    p,fl,W,H=e[:4]; L=W*H if e8 else W*H//2; b=np.frombuffer(bytes(f[p:p+L]).ljust(L,b'\0'),np.uint8); v=b.reshape(H,W) if e8 else np.stack([b>>4,b&15],1).reshape(H,W)
    if fl&1: v=v[:,::-1]
    if fl&2: v=v[::-1]
    return v
def desired(f0,m,old,new):
    """조각마다 새 내용(bytes). 바뀐 화소를 위 조각부터 맞춘다"""
    E=m[4]; x0=min(e[5] for e in E); y0=min(e[6] for e in E); todo=old!=new; out=[None]*len(E)
    for k in range(len(E)-1,-1,-1):
        p,fl,W,H,pal,x,y=E[k]; s=np.s_[y-y0:y-y0+H,x-x0:x-x0+W]; t=todo[s]; v=untile(f0,E[k],b8(m)).copy()
        if t.any():
            n=new[s]; hit=t&(n>0) if b8(m) else t&(n>0)&(n>>4==(pal&15)); v[hit]=n[hit]&(255 if b8(m) else 15); v[t&~hit]=0; todo[s]&=~hit
        if fl&2: v=v[::-1]
        if fl&1: v=v[:,::-1]
        g=v.reshape(-1); out[k]=(g if b8(m) else (g[0::2]<<4)|g[1::2]).astype(np.uint8).tobytes()
    top={}
    for k in range(len(E)-1,-1,-1):   # 같은 조각이 같은 자리에 겹쳐 있으면 모두 맨 위 것과 같게(옛 조각을 남기지 않게)
        e=E[k]; q=(e[0],e[1],e[2],e[3],e[5],e[6]); out[k]=top.setdefault(q,out[k])
    return out
def unify(T,want):
    """같은 원본 조각의 새 내용이 여러 그림에서 다를 때, 가려진 곳만 다르면 하나로 합친다"""
    G={}
    for i,w in want.items():
        m=T[i]; E=m[4]; e8=b8(m); x0=min(e[5] for e in E); y0=min(e[6] for e in E); x1=max(e[5]+e[2] for e in E); y1=max(e[6]+e[3] for e in E); cov=np.zeros((y1-y0,x1-x0),bool)
        for k in range(len(E)-1,-1,-1):
            p,fl,W,H,pal,x,y=E[k]; s=np.s_[y-y0:y-y0+H,x-x0:x-x0+W]
            v=untile(w[k],(0,fl,W,H),e8).copy(); vis=~cov[s]; G.setdefault((p,fl,W,H,e8),[]).append((i,k,v,vis.copy())); cov[s]|=v>0
    for q,L in G.items():
        if len({bytes(want[i][k]) for i,k,_,_ in L})<2: continue
        done=[]
        for i,k,v,vis in sorted(L,key=lambda t:-int(t[3].sum())):
            for j,h,c in done:
                if (v[vis]==c[vis]).all(): want[i][k]=want[j][h]; break
            else: done.append((i,k,v))
def commit(f0,T,want):
    """want {번호:[조각 내용]} -> 새 파일. 조각 자리를 다시 배정(원래 자리 -> 안 쓰게 된 자리 -> 파일 끝)"""
    f=bytearray(f0); n=len(f0); cl=np.zeros(n,np.uint8); refd=np.zeros(n,np.uint8); pend=[]; new={}
    B={}
    for i,m in enumerate(T):
        for k,e in enumerate(m[4]):
            p=e[0]; L=e[2]*e[3]//(1 if b8(m) else 2); b=want[i][k] if i in want else bytes(f0[p:p+L]).ljust(L,b'\0'); B[i,k]=b; refd[p:p+L]=1
            if b==bytes(f0[p:p+L]): cl[p:p+L]=1
    for i in want:
        for k,e in enumerate(T[i][4]):
            p=e[0]; b=B[i,k]; L=len(b)
            if bytes(f[p:p+L])==b and cl[p:p+L].all(): continue
            if p+L<=n and not cl[p:p+L].any(): cl[p:p+L]=1; f[p:p+L]=b
            else: pend.append((L,b))
    for m in T: cl[m[0]:m[0]+12+12*len(m[4])]=1
    free=(refd==1)&(cl==0); runs=[]; q=np.flatnonzero(np.diff(np.concatenate([[0],free.astype(int),[0]])))
    for a,b in zip(q[::2],q[1::2]):
        a=int(a)+7&~7; 
        if b-a>=32: runs.append([a,int(b)])
    for L,b in sorted(set(pend),key=lambda t:(-t[0],t[1])):
        if b in new: continue
        c=[r for r in runs if r[1]-r[0]>=L]
        if c: r=min(c,key=lambda r:r[1]-r[0]); new[b]=r[0]; f[r[0]:r[0]+L]=b; r[0]+=L+7&~7
        else:
            while len(f)&15!=8: f.append(0)
            new[b]=len(f); f+=b
    for (i,k),b in B.items():
        e=T[i][4][k]; p=e[0]
        if bytes(f[p:p+len(b)]).ljust(len(b),b'\0')!=b:
            a=T[i][0]+12+12*k; f[a+1:a+4]=new[b].to_bytes(3,'big')
    while len(f)&15: f.append(0)
    return f,len(f)-len(f0)
def spec(n):
    p='tr/img/%03d.txt'%n; L=[]; H={}; ST={}
    if os.path.exists(p):
        for l in open(p,encoding='utf8'):
            l=l.rstrip('\n')
            m=re.match(r'#style (\w+):(.*)$',l)
            if m: ST[m[1]]=m[2].split(); continue
            if l.startswith('#'):
                for m in re.finditer(r'(\w+)=(\S+)',l): H.setdefault(m[1],m[2])
                continue
            if not l.strip(): continue
            q=l.split('|'); k=re.match(r'([\d,]+)(?:@(-?\d+),(-?\d+),(-?\d+),(-?\d+))?$',q[0].strip()); 
            if not k: raise Exception('%03d 지시 오류: %s'%(n,l))
            o={}
            ws=[]
            for w in (q[2].split() if len(q)>2 else []):
                if w[0]=='@': ws+=ST[w[1:]]
                else: ws.append(w)
            for w in ws:
                a,_,b=w.partition('='); o[a]=b
            for a,b in H.items():
                if a not in('pal',): o.setdefault(a,b)
            o={a:b for a,b in o.items() if b!='-'}
            for z in k[1].split(','): L.append((int(z),tuple(int(v) for v in k.groups()[1:]) if k[2] else None,q[1] if len(q)>1 else '',o))
    return L,H
INH={96:[75]}
def apply(n,only=None):
    f0=files()[n]; T=find(f0); S,H=spec(n); rep=[]; by={}; want={}
    for i,r,t,o in S: by.setdefault(i,[]).append((r,t,o))
    for i,L in by.items():
        C,_,_=compose(f0,T[i]); N=C.copy(); msg=[]
        for r,t,o in L:
            r=r or (0,0,C.shape[1],C.shape[0]); r=(max(0,r[0]),max(0,r[1]),min(C.shape[1],r[2]),min(C.shape[0],r[3]))
            try: A,w=redraw(N if 'on' in o else C,r,t,o,'%03d:%d %s'%(n,i,t))
            except Exception as e: msg.append('!! %s: %s'%(t,e)); continue
            N[r[1]:r[3],r[0]:r[2]]=A; msg.append('%s: %s'%(t,w))
        want[i]=desired(f0,T[i],C,N); rep.append([i,C,N,msg,0])
    for i in INH.get(n,[]):   # 합쳐 놓은 그림: 손대지 않은 조각은 따로 번역된 쪽을 따른다
        for k,e in enumerate(T[i][4]):
            org=bytes(f0[e[0]:e[0]+len(want[i][k])])
            if want[i][k]!=org: continue
            c=Counter(want[j][h] for j in want if j!=i for h,x in enumerate(T[j][4]) if x[:4]==e[:4] and want[j][h]!=org)
            if c: want[i][k]=c.most_common(1)[0][0]
    unify(T,want); f,grow=commit(f0,T,want); T2=find(bytes(f)); out=[]
    if len(T2)<len(T): print('!! 표가 깨짐',len(T),len(T2))
    P={m[0]:m for m in T2}
    for r in rep:
        N2,_,_=compose(f,P[T[r[0]][0]]); r[4]=int((N2!=r[2]).sum()); r[2]=N2
        if not only or r[0] in only: out.append(r)
    return f,out,T,H,grow
def pal(n,H,k=None):
    s=k if k is not None else H.get('pal','0'); src=n; off=0
    if ':' in s: a,b=s.split(':'); src=int(a); s=b
    off=int(s,16) if s.startswith('0x') else int(s)*0x200
    b=np.frombuffer(files()[src][off:off+0x200].ljust(512,b'\0'),'>u2').astype(int); P=np.stack([(b>>11&31)*8,(b>>6&31)*8,(b>>1&31)*8],1).astype(np.uint8); return P
def pict(C,P,s=2):
    R=P[C]; R[C==0]=(90,90,140); im=Image.fromarray(R); return im.resize((im.width*s,im.height*s),0)
def preview(n,only=None,s=2):
    f,rep,T,H,grow=apply(n,only); WW=1200; HH=1100; x=y=rh=k=0; M=Image.new('RGB',(WW,HH),(40,40,40)); D=ImageDraw.Draw(M); out=[]; P=pal(n,H)
    def flush():
        nonlocal M,D,x,y,rh,k
        p='shots/im_%03d_%d.png'%(n,k); M.crop((0,0,WW,max(10,min(HH,y+rh+2)))).save(p); out.append(p); k+=1; M=Image.new('RGB',(WW,HH),(40,40,40)); D=ImageDraw.Draw(M); x=y=rh=0
    for i,C,N,msg,lost in rep:
        a,b=pict(C,P,s),pict(N,P,s); w=max(a.width,24); h=a.height*2+13
        if x+w>WW: x=0; y+=rh+3; rh=0
        if y+h>HH: flush()
        D.text((x,y-1),str(i),fill=(255,255,0)); M.paste(a,(x,y+10)); M.paste(b,(x,y+12+a.height)); x+=w+4; rh=max(rh,h)
        bad=[m for m in msg if '!!' in m or '너무' in m or '잘림' in m]
        if bad or lost>0: print(i,'; '.join(bad),'못쓴화소%d'%lost if lost else '')
    flush(); print(len(rep),'개','파일 늘어남 %d바이트'%grow,out)
def zoom(n,i,rect=None,k=None,s=4):
    f=files()[n]; T=find(f); C,_,_=compose(f,T[i]); S,H=spec(n); P=pal(n,H,k); print('크기',C.shape[1],C.shape[0],'팔레트 묶음',sorted(set((C[C>0]>>4).tolist())))
    r=rect or (0,0,C.shape[1],C.shape[0]); Q=C[r[1]:r[3],r[0]:r[2]]; s=min(8,max(1,min(1150//Q.shape[1],1000//Q.shape[0]))); im=pict(Q,P,s); M=Image.new('RGB',(im.width+30,im.height+14),(30,30,30)); M.paste(im,(30,14)); D=ImageDraw.Draw(M)
    for x in range((r[0]+9)//10*10,r[2],10):
        X=30+(x-r[0])*s; D.line((X,12,X,M.height),fill=(255,0,0) if x%50==0 else (110,60,60))
        if x%20==0: D.text((X-6,0),str(x),fill=(255,255,255))
    for y in range((r[1]+9)//10*10,r[3],10):
        Y=14+(y-r[1])*s; D.line((28,Y,M.width,Y),fill=(255,0,0) if y%50==0 else (110,60,60)); D.text((2,Y-6),str(y),fill=(255,255,255))
    p='shots/z_%03d_%d.png'%(n,i); M.save(p); print(p); print('색 수',Counter(Q.ravel().tolist()).most_common(14))
if __name__=='__main__':
    if sys.argv[1]=='zoom':
        r=None;k=None
        for a in sys.argv[4:]:
            if a.startswith('pal='): k=a[4:]
            else: r=tuple(int(v) for v in a.split(','))
        zoom(int(sys.argv[2]),int(sys.argv[3]),r,k)
    else: preview(int(sys.argv[1]),[int(v) for v in sys.argv[2:]] or None)
