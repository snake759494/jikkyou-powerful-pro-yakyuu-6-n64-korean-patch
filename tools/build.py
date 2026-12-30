import os
"""한글 롬 빌드: python tools/build.py [out.z64]"""
import sys,struct,json,bisect
sys.path.insert(0,'tools')
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from ko import *
import lib_asm,kbd
from lib import ROM,HD
from seg import SEG,seg_of,hw
from klz import dec as _d
FT=0x2a710
F11=ImageFont.truetype('fonts/Galmuri11.ttf',12); F9=ImageFont.truetype('fonts/Galmuri9.ttf',10); FC=ImageFont.truetype('fonts/Galmuri11-Condensed.ttf',12); F7=ImageFont.truetype('fonts/Galmuri7.ttf',8)
W=lambda *a:b''.join(struct.pack('>H',x&0xffff) for x in a)
def text_mask(s,f,adv,w,h=16,x0=1,y0=2):
    im=Image.new('1',(w,h)); d=ImageDraw.Draw(im); d.fontmode='1'
    for i,c in enumerate(s): d.text((x0+round(i*adv),y0),c,font=f,fill=1)
    return np.array(im)
def outline(m):
    p=np.pad(m,1); o=np.zeros_like(p)
    for dy in(-1,0,1):
        for dx in(-1,0,1): o|=np.roll(np.roll(p,dy,0),dx,1)
    o=o[1:-1,1:-1]; return np.where(m,1,np.where(o,2,0)).astype(np.uint8)
def pack4(g): f=g.reshape(-1); return bytes((f[0::2]<<4|f[1::2]).astype(np.uint8))
def center(m):
    """가로 가운데로"""
    xs=np.where(m.any(0))[0]
    if len(xs)==0: return m
    w=m.shape[1]; t=(w-(xs[-1]-xs[0]+1))//2-xs[0]
    return np.roll(m,t,1)
F14=ImageFont.truetype('fonts/Galmuri14.ttf',15)
def glyph(c): return pack4(outline(text_mask(c,F11,12,16,x0=2,y0=2)))  # 원본 글자심 12x12에 맞춤
def tiles(s):
    n=len(s)
    if n==4: m=text_mask(s,F11,11.8,48,x0=1,y0=2)
    elif n==5: m=text_mask(s,F9,9.4,48,x0=1,y0=3)
    else: m=text_mask(s,F7,7.9,48,x0=1,y0=4)
    g=outline(m); return [pack4(g[:,i*16:i*16+16]) for i in range(3)]
def half(c): return outline(center(text_mask(c,F11,8,8,x0=1,y0=2)))
def fin(ch):
    k=(ord(ch)-0xac00)%28; return 0 if k==0 else 1 if k==8 else 2
class B: pass
def crc6102(r):
    M=0xffffffff; s=0xF8CA4DDC; t1=t2=t3=t4=t5=t6=s
    for (d,) in struct.iter_unpack('>I',bytes(r[0x1000:0x101000])):
        n=(t6+d)&M
        if n<t6: t4+=1
        t6=n; t3^=d; k=d&31; x=((d<<k)|(d>>(32-k)))&M if k else d
        t5=(t5+x)&M
        t2^= x if t2>d else t6^d
        t1+=t5^d
    return (t6^(t4&M)^t3)&M,(t5^t2^(t1&M))&M
def main(out='out/ko.z64'):
    rom=bytearray(ROM); rom.extend(bytes(0x2000000-len(rom)))
    end=[0xfe75fc+15&~15]
    def putfile(n,b):
        o=end[0]+15&~15; rom[o:o+len(b)]=b; struct.pack_into('>II',rom,FT+8*n,o,o+len(b)); end[0]=o+len(b)
    if struct.pack('>II',*crc6102(ROM))!=ROM[0x10:0x18]: raise Exception('crc')
    M,four,slots,npri,A=build_map()
    # --- 이름 타일
    f1=bytearray(open('data/f/001.bin','rb').read()); GO=0x1a0
    tl={}; tlist=[]; NM={}; tfin={}
    avail=list(range(1,0x51))+slots[::-1]
    for v in four:
        cs=[]
        for k,t in enumerate(tiles(v)):
            key=(t,k==2 and fin(v[-1]))
            if key not in tl:
                tl[key]=avail.pop(0); f1[GO+(tl[key]-1)*128:GO+tl[key]*128]=t
                if k==2: tfin[tl[key]]=fin(v[-1])
            cs.append(tl[key])
        NM[v]=cs
    used=set(tl.values()); slots=[c for c in range(0x181,0x6c1) if c not in KEEP and c not in used]
    # 40칸은 낱자, 나머지는 가나다순 음절
    J0=slots[0]; JS=slots[:40]; assert JS==list(range(J0,J0+40)); slots=slots[40:]
    pri=[c for c,k in sorted(M.items(),key=lambda x:x[1]) if 0x81<=k<=0x120]; ps=set(pri); assert len(pri)==160
    want=dict.fromkeys(c for c in A if c not in ps)
    base=lambda c:chr(ord(c)-(ord(c)-0xac00)%28)
    def need(c):
        """c를 조합해 가는 데 필요한 음절"""
        j=kbd.JONG[(ord(c)-0xac00)%28]; r=[base(c),c]
        if j in kbd.SPL: r.insert(1,chr(ord(base(c))+kbd.JONG.index(kbd.SPL[j][0])))
        return r
    for c in list(want)+pri:
        for x in need(c):
            if x not in ps: want.setdefault(x)
    for c in list(dict.fromkeys(EXTRA))+list(FILL):
        if isk(c):
            n=[x for x in need(c) if x not in ps and x not in want]
            if len(want)+len(n)<=len(slots): want.update(dict.fromkeys(n))
    print("음절",len(want)+160,"이름용 빠짐","".join(c for c in dict.fromkeys(EXTRA) if isk(c) and c not in want and c not in ps)); assert len(want)<=len(slots); rest=sorted(want)
    for c in rest: M.pop(c,None)
    skips=set(range(slots[0],0x6c1))-set(slots)
    M.update(zip(rest,slots)); slots=slots[len(rest):]
    json.dump({'M':M,'NM':NM,'H':H,'FULL':FULL},open('out/map.json','w',encoding='utf8'),ensure_ascii=False)
    for c,k in zip(kbd.JAMO,JS): f1[GO+(k-1)*128:GO+k*128]=glyph(c)
    for c,k in M.items(): f1[GO+(k-1)*128:GO+k*128]=glyph(c)
    HO=GO+0x6c0*128
    def puthalf(k,g):  # k=0x801~ , 16x16 한 글자에 반각 2개
        i=k-0x801; o=HO+(i//2)*128; a=np.frombuffer(bytes(f1[o:o+128]),np.uint8); a=np.stack([a>>4,a&15],1).reshape(16,16).copy()
        a[:,(i&1)*8:(i&1)*8+8]=g; f1[o:o+128]=pack4(a)
    for c in FREE_H:
        if c!='_': puthalf(H[c],half(c))
    R={v:k for k,v in M.items()}; FH={'0':2,'1':1,'3':2,'6':2,'7':1,'8':1,'L':1,'R':1,'M':2,'N':2,'l':1,'r':1,'m':2,'n':2}
    RH={v:k for k,v in H.items()}
    def final(c):
        if c in R: return fin(R[c])
        if c in tfin: return tfin[c]
        return FH.get(RH.get(c,''),0)
    lib,ent,V=lib_asm.build(M,H,final)
    lib=bytearray(lib); assert len(lib)<=lib_asm.LIM-lib_asm.BASE; pool=[(lib_asm.BASE+len(lib)+3&~3,lib_asm.LIM)]
    lib+=bytes(lib_asm.LIM-lib_asm.BASE-len(lib)); lo_=end[0]+15&~15; end[0]=lo_+len(lib)
    J=lambda a:struct.pack('>II',0x08000000|(a&0xfffffff)>>2,0)
    def pat(seg,va,b): a,r,n=SEG[seg]; rom[va-r+a:va-r+a+len(b)]=b
    sw,st=lib_asm.strw(lo_,len(lib)); pat('boot',0x8000b2b4,sw); pat('boot',0x80000dec,struct.pack('>I',0x0c000000|(st&0xfffffff)>>2))
    pat('D',0x80215038,struct.pack('>II',0x08000000|(0x2150ec>>2),0)); pat('D',0x80215178,J(ent['D']))
    pat('E',0x801f8d64,J(ent['E']))
    pat('main',0x8012c728,lib_asm.walk())
    # 경기 때 늘 싣는 56자: 원래의 한자 대신 자주 쓰는 음절
    cnt=__import__('collections').Counter(c for t in cstr().values() for c in t if M.get(c,0)>=0x181); L=[M[c] for c,_ in cnt.most_common(56)]; pat('main',0x80162170,W(*L))
    # --- 이름 입력판
    zb,ze,ZT=kbd.build(ROM,M,J0,pri,rest,skips,H,set(M.values())|set(JS)|used)
    zo=end[0]+15&~15; rom[zo:zo+len(zb)]=zb; end[0]=zo+len(zb)
    hl=lambda op,rt,rs,a:(op<<26|rs<<21|rt<<16|(a&0xffff))
    def lia(seg,va,rt,a): pat(seg,va,struct.pack('>I',hl(15,rt,0,lib_asm.hi(a)))); pat(seg,va+4,struct.pack('>I',hl(9,rt,rt,a)))
    def jal(a): return struct.pack('>I',0x0c000000|(a&0xfffffff)>>2)
    for seg,ld,tb,gr,k in(('D',0x801f8458,(0x801face0,0x801fad04,0x801fad68,0x801fadd8),(0x801fadf0,0x801fadf8),{'key':0x801fc564,'del':(0x801fc3e0,0x801fc7a4),'pg':0x801fb248}),
                       ('A',0x801f5d54,(0x801f452c,0x801f4550,0x801f45b4,0x801f4624),(0x801f463c,0x801f4644),{'key':0x801f65d4,'del':(0x801f64a8,0x801f67e0),'pg':0x801f4a1c})):
        lia(seg,ld,4,zo); lia(seg,ld+0x10,6,zo+len(zb)+7&~7)
        for va,t in zip(tb,ZT): lia(seg,va,21,t)
        pat(seg,k['key'],J(ze[seg+'_key'])); pat(seg,k['pg'],J(ze[seg+'_pg']))
        for d in k['del']: pat(seg,d,jal(ze[seg+'_del']))
    # 음절 목록 포인터표(0x800cb2ec)를 쓰는 곳: lui 0x800d + -0x4d14
    n=0
    for seg in 'AD':
        a0,r0,ln=SEG[seg]
        for o in range(a0,a0+ln,4):
            w=struct.unpack_from('>I',ROM,o)[0]
            if w>>26==35 and w&0xffff==0xb2ec:
                rs=w>>21&31; q=o-4
                while True:
                    x=struct.unpack_from('>I',ROM,q)[0]
                    if x>>26==15 and x>>16&31==rs: break
                    q-=4; assert o-q<0x20
                struct.pack_into('>H',rom,q+2,lib_asm.hi(ZT[4])); struct.pack_into('>H',rom,o+2,ZT[4]&0xffff); n+=1
    print('음절표 참조',n)
    # --- 암호 글자(반각 가나 64자): 소리대로 적은 반각 한글로. 0x801+k -> 0x830+k
    KA='아이우에오카키쿠케코사시스세소타치츠테토나니누네노하히후헤호마미무메모야유요라리루레로와을응'
    PW={0x801+i:c for i,c in enumerate(KA)}; assert len(KA)==46
    PW.update({0x838+i:c for i,c in enumerate('가기구게고자지즈제조다디두데도바비부베보')})
    for k,c in PW.items(): puthalf(k+0x30,outline(center(text_mask(c,FC,8,8,x0=0,y0=2))))
    for a in range(0x95b98,0x95de2,2):
        c=hw(a)
        if c in PW: rom[a:a+2]=W(c+0x30)
    for a in (0xabe64,0x2a03f8):  # 암호 표시: 탁음(빨강) 판정 기준도 같이 옮김
        assert hw(a+2)==0x838; rom[a+2:a+4]=W(0x868)
    # --- 페넌트 약칭 입력판(반각 4글자, 코드=0x800|바이트): 5칸x5묶음x9줄
    PX='파피푸페포거너더러머버서어저허그느드르므브트프흐으한김박최정강신윤장임송양'; hk={c:k+0x30 for k,c in PW.items()}
    for i,c in enumerate(PX): hk[c]=0x87c+i; puthalf(0x87c+i,outline(center(text_mask(c,FC,8,8,x0=0,y0=2))))
    assert 0x87c+len(PX)-1<=0x8a0
    hk.update({c:k for c,k in H.items() if k<0x830}); hk.update({chr(65+i):0x8a1+i for i in range(26)}); hk.update({chr(48+i):0x8bb+i for i in range(10)})
    BD=['아이우에오카키쿠케코사시스세소타치츠테토나니누네노','하히후헤호마미무메모야유요와을라리루레로응으한김박','가기구게고자지즈제조다디두데도바비부베보파피푸페포',
        '거너더러머버서어저허그느드르므브트프흐 최정강신윤','장임송양                     ','abcdefghijklmnopqrstuvwxy','z                        ','ABCDEFGHIJKLMNOPQRSTUVWXY','Z    0123456789']
    for r,l in enumerate(BD):
        l=l.ljust(25)[:25]; c=[hk[x] if x!=' ' else 0x800 for x in l]
        for i,k in enumerate(c):
            if r*25+i<0xdc and not(r==8 and i>=15): rom[0x187610-0x114+r*25+i]=k&0xff if k!=0x800 else 0
        g=[]
        for q in range(5): g+=c[q*5:q*5+5]+[0x800]
        o=0x187610+r*60
        if r==8: g[18:]=[hw(o+2*i) for i in range(18,29)]
        rom[o:o+58]=W(*g[:29])
    # --- 글자 부호화
    def enc(t,tight=True,tags=True):
        L=[]; i=0
        PR={'. ':0x908,', ':0x909,'! ':0x90a,'? ':0x90b}
        while i<len(t):
            m=TAG.match(t,i)
            if m: L.append(0x901+TAGS.index(m[1])); i=m.end(); continue
            if tight and t[i:i+2] in PR and i+2<len(t): L.append(PR[t[i:i+2]]); i+=2; continue
            c=t[i]; i+=1
            if c=='/': L.append('/')
            elif c=='_': L.append(0)
            elif c==' ': L.append(SP)
            elif c in M: L.append(M[c])
            elif c in H: L.append(H[c])
            elif c in FULL: L.append(FULL[c])
            else: raise Exception('글자 없음 %r in %r'%(c,t))
        return L
    # --- 석세스 대본
    import script,escript
    from mksrc import t12,t16
    sid=HD('meta/ids_story.json'); st=story(); P=script.parse(); F=script.F
    nb=bytearray(); pos={}
    GAPS=json.load(open('meta/gaps.json'))
    def gap(i,P,T,key):   # 줄바꿈 없이 이어지는 조각 사이 띄어쓰기
        j=i+1; five=False; S=T is st; a=T[key(P[i][3])]
        while j<len(P) and P[j][1] in((3,9,5,0x3a) if S else (3,9)): five|=P[j][1]==5; j+=1
        if j==len(P) or not a or a=='.': return ''
        if S and P[j][1] in(0xb,0x2c):   # 이름을 찍는 호출
            if a[-1] not in ',.!?' and a not in('아앗','흐~음') and not a.endswith('그럼 슬슬'): return ''
            k=j
            if P[j][1]==0xb:
                k=PX[script.LAB[P[j][3][0]]]
                for _ in range(30):   # 색·조건 분기·점프를 따라 첫 문장까지
                    if P[k][1]==0xa: k=PX[script.LAB[P[k][3][0]]]
                    elif P[k][1] in(9,0xe,0xf): k+=1
                    else: break
            return ' ' if P[k][1]==0x2c or P[k][1]==0 and P[k][3] and isk(T[key(P[k][3])][:1] or ' ') else ''
        if P[j][1] or not P[j][3]: return ''
        ka=key(P[i][3]); kb=key(P[j][3]); b=T[kb]
        if not b or a[-1] in ' /': return ''
        H=isk(b[0]) or b[0].isalnum() or b[0]=='('
        if S and ([ka,kb] in GAPS or five and H): return ' '
        return ' ' if a[-1] in ',.!?)' and H else ''
    PX={p[0]:i for i,p in enumerate(P)}
    # 호출(이름·낱말) 바로 뒤에 붙는 문장 가운데 조사가 아닌 것: 앞에 한 칸
    LEAD={3497,4525,4532,4639,4646,4772,1103,5945,3394,2398,142,6878,6880}
    def lead(i):
        k=sid[t12(P[i][3])]
        if k not in LEAD: return ''
        j=i-1
        while j>=0 and P[j][1] in(9,3): j-=1
        if P[j][1]==0x2c: return ' '
        if P[j][1]!=0xb: return ''
        j=PX[script.LAB[P[j][3][0]]]; t=''
        for _ in range(60):
            o=P[j][1]
            if o==8: break
            if o==0xa: j=PX[script.LAB[P[j][3][0]]]; continue
            if o in(6,7): t=''
            if o==0 and P[j][3]: t=st[sid[t12(P[j][3])]]
            if o==0x2c: t='이름'
            j+=1
        return ' ' if t and t[-1] not in ' /.' else ''
    for i,p in enumerate(P):
        nx=P[i+1][0] if i+1<len(P) else script.TB
        if i and P[i-1][1] in(8,0xa):   # 블록은 4바이트 정렬
            while len(nb)&3: nb+=b'\0'
        pos[p[0]]=len(nb)
        if p[1]==0 and p[3]:
            c=[0x800 if x=='/' else x for x in enc(lead(i)+st[sid[t12(p[3])]]+gap(i,P,st,lambda t:sid[t12(t)]))]+[0xfff]
            nb+=F[p[0]:p[0]+2]; h=''.join('%03x'%x for x in c); h+='0'*(-len(h)%4); nb+=bytes.fromhex(h)
        else:
            nb+=F[p[0]:p[0]+(4 if p[1]==0 else 2+2*script.ARG[p[1]])]
            if p[0] in(0xe924,0xe930):   # "파워풀대학 0-0 관료대학": 이름과 점수 사이 한 칸
                h=''.join('%03x'%x for x in enc(' ')+[0xfff]); h+='0'*(-len(h)%4); nb+=F[0xe92a:0xe92c]+bytes.fromhex(h)
    while len(nb)&3: nb+=b'\0'
    print('대본 %x / %x'%(len(nb),script.TB)); assert len(nb)<=script.TB
    nf=bytearray(F); nf[:script.TB]=bytes(script.TB); nf[:len(nb)]=nb
    for i,l in enumerate(script.LAB): struct.pack_into('>I',nf,script.TB+4*i,0x03000000|pos[l])
    putfile(229,bytes(nf))
    import scrref,estref   # 라벨표 밖의 직접 주소
    def hilo(o,q,v): struct.pack_into('>H',rom,o+2,(v+0x8000)>>16); struct.pack_into('>H',rom,q+2,v&0xffff)
    for o in scrref.words(): struct.pack_into('>I',rom,o,0x03000000|pos[scrref.W(o)&0xffffff])
    for o,q,v in scrref.codeptrs(): hilo(o,q,0x03000000|pos[v])
    # --- 페넌트 대본
    eid=HD('meta/ids_est.json'); es=load('tr/ko/e0.txt'); P=escript.parse(); nb=bytearray(); pos={}
    # 같은 내용의 단락은 하나만 둔다
    seen={}; skip={}; st0=[i for i,p in enumerate(P) if i==0 or p[0] in escript.LS]+[len(P)]
    for a,b in zip(st0,st0[1:]):
        if P[b-1][1] not in(8,0xa): continue
        k=tuple((p[1],p[2],tuple(p[3])) for p in P[a:b])
        if k in seen and a and P[a-1][1] in(8,0xa): skip.update({i:P[seen[k]+i-a][0] for i in range(a,b)})
        else: seen.setdefault(k,a)
    for i,p in enumerate(P):
        if i in skip: pos[p[0]]=pos[skip[i]]; continue
        pos[p[0]]=len(nb)
        if p[1]==0 and p[3]:
            c=[0x4000 if x=='/' else x for x in enc(es[eid[t16(p[3])]]+gap(i,P,es,lambda t:eid[t16(t)]))]; nb+=ROM[p[0]:p[0]+4]+W(*c,0xffff)
        elif p[1]==0: nb+=ROM[p[0]:p[0]+6]
        else: nb+=ROM[p[0]:p[0]+2+2*escript.ARG[p[1]]]
    room=escript.TB-escript.A0; print('페넌트 %x / %x'%(len(nb),room)); assert len(nb)<=room
    rom[escript.A0:escript.TB]=nb+bytes(room-len(nb))
    for i,l in enumerate(escript.LAB): struct.pack_into('>I',rom,escript.TB+4*i,escript.A0+pos[l]+escript.D)
    w,pr=estref.refs(); LD=escript.A0+escript.D
    for o,v in w: struct.pack_into('>I',rom,o,LD+pos[v])
    for o,q,v,k in pr:
        if k==9: hilo(o,q,LD+pos[v])
    EXT={}
    # --- C 문자열
    cap={}
    for l in open('meta/cs.txt',encoding='utf8'):
        if l[0]!='#': a,c,_=l.split(' ',2); cap[int(a,16)]=int(c)+1
    cap.update({a:17 for a in(0x17bc6c,0x17bc8e,0x17bcb0,0x17bcd2,0x17becc,0x17beee,0x17bf10)});  cap[0x2a3b60]=18; cap[0x291310]=cap[0x291354]=34
    CS=cstr(); free={}; big=[]; 
    lw=lambda t:sum(2 if ord(c)>127 or c=='_' else 1 for c in TAG.sub('가',t))
    def wrap(t,n):
        L=['']
        for w in t.split(' '):
            if L[-1] and lw(L[-1])+1+lw(w)>n: L.append(w)
            else: L[-1]+=(' ' if L[-1] else '')+w
        return '/'.join(L)
    for a,t in CS.items():
        if 0x92240<=a<0x93000 or a==0x95194: continue
        s=seg_of(a)
        if 0x2250b0<=a<0x225b00: t=wrap(t,34); assert t.count("/")<8,(hex(a),t); os.environ.get("SNL") and print(t.count("/")+1,t)
        if 0x189260<=a<0x189600: continue
        c=[0x90c if x=='/' else x for x in enc(t,tight=False,tags=False)]; c=[0x800 if x==SP else x for x in c]
        n=cap[a]
        if len(c)+1<=n:
            rom[a:a+2*len(c)+2]=W(*c,0xffff)
            if n-len(c)-1>=8: free.setdefault(s,[]).append((a+2*len(c)+2,a+2*n))
        else: big.append((len(c)+1,a,c,s,n))
    lost=0; seen={}; from seg import refs; RF=refs(); MV=[]
    def ptr(a,va):   # 포인터로 불리는 곳은 새 자리를 바로 가리키게(0x90d 를 모르는 출력 코드 대비)
        k=[r for r in RF.get(a,[]) if r[0]=='p']; MV.append((a,len(k),[r for r in RF.get(a,[]) if r[0]!='p']))
        for r in k: struct.pack_into('>I',rom,r[1],va)
    for ln,a,c,s,n in sorted(big,reverse=True):
        if (s,tuple(c)) in seen: va=seen[s,tuple(c)]; rom[a:a+6]=W(0x90d,va>>16,va&0xffff); ptr(a,va); continue
        dst=None; L=sorted(free.get(s,[]),key=lambda r:r[1]-r[0])
        for r in L:
            if r[1]-r[0]>=2*ln:
                free[s].remove(r); dst=r[0]; free[s].append((r[0]+2*ln,r[1])); g=SEG[s]; va=dst-g[0]+g[1]; rom[dst:dst+2*ln]=W(*c,0xffff); break
        if dst is None:
            r=pool[0]
            if r[1]-r[0]>=2*ln: va=r[0]; pool[0]=(r[0]+2*ln,r[1]); q=va-lib_asm.BASE; lib[q:q+2*ln]=W(*c,0xffff)
            else: lost+=1; print('자리 없음 %s %x %d>%d %s'%(s,a,ln,n,CS[a])); continue
        k=min(n-3,max(0,0)); 
        if n<3: print('짧음 %x'%a); lost+=1; continue
        seen[s,tuple(c)]=va; rom[a:a+6]=W(0x90d,va>>16,va&0xffff); ptr(a,va)
    va=pool[0][0]; q=va-lib_asm.BASE; lib[q:q+6]=W(M['아'],M['이'],0xffff); pool[0]=(va+8,pool[0][1]); AI=va
    for r in RF.get(0x95194,[]):
        if r[0]=='p': struct.pack_into('>I',rom,r[1],AI)
        else: print('!! 95194 즉치',r)
    if os.environ.get('MV'): [print('%x'%a,k,o,CS[a]) for a,k,o in MV]
    print('옮긴 문자열',len(big),'못 넣음',lost,'pool 남음',pool[0][1]-pool[0][0])
    # --- 팩 안내창·저장 메시지(파일 023의 0xac00, 파일 035: 반각 글꼴)
    PKS={a:t for a,t in CS.items() if 0x92240<=a<0x93000 or 0x189260<=a<0x189600}
    pk={c:0x8de+i for i,c in enumerate(sorted({c for t in PKS.values() for c in t if isk(c)}))}; assert max(pk.values())<0x980
    for i in range(26): pk[chr(65+i)]=0x8a1+i
    for i in range(10): pk[chr(48+i)]=0x8bb+i
    pk.update({' ':0x800,'!':0x8cc,'?':0x8ce,'.':0x8d1,',':0x8d3,'-':0x8d7,'/':0x8d8})
    def setpk(f,o0):
        for c,k in pk.items():
            if not isk(c): continue
            i=k-0x801; o=o0+(i//2)*128; a=np.frombuffer(bytes(f[o:o+128]),np.uint8); a=np.stack([a>>4,a&15],1).reshape(16,16).copy()
            a[:,(i&1)*8:(i&1)*8+8]=text_mask(c,FC,8,8,x0=0,y0=2)*2; f[o:o+128]=pack4(a)
    f35=bytearray(open('data/f/035.bin','rb').read()); setpk(f35,0); putfile(35,bytes(f35))
    EXT[23]=lambda f:setpk(f,0xac00)
    import title; EXT[244]=title.patch
    import hr3d; EXT[87]=hr3d.patch
    for a,t in PKS.items():
        c=[pk[x] for x in t.rstrip()]; n=cap[a]
        if len(c)+1>n: print('안내창 넘침 %x %d>%d %s'%(a,len(c)+1,n,t)); c=c[:n-1]
        rom[a:a+2*n]=W(*c,*[0xffff]*(n-len(c)))
    # --- 그림
    import img,glob,re,hashlib
    q=os.environ.get('NOIMG',''); NOIMG=set(range(999)) if q=='all' else {int(x) for x in q.split(',') if x}
    for p in sorted(glob.glob('tr/img/[0-9]*.txt')):
        n=int(re.search(r'(\d+)\.txt',p)[1])
        if n not in img.files() or n in NOIMG: continue
        ky=hashlib.md5(open(p,'rb').read()+open('tools/img.py','rb').read()).hexdigest(); cf='out/imgc/%03d_%s'%(n,ky)
        if os.path.exists(cf): d=bytearray(open(cf,'rb').read())
        else:
            d=bytearray(img.apply(n)[0]); os.makedirs('out/imgc',exist_ok=True)
            for z in glob.glob('out/imgc/%03d_*'%n): os.remove(z)
            open(cf,'wb').write(d)
        if n in EXT: EXT.pop(n)(d)
        putfile(n,bytes(d))
    for n,f in EXT.items(): d=bytearray(open('data/f/%03d.bin'%n,'rb').read()); f(d); putfile(n,bytes(d))
    import texko
    for n in texko.FILES:
        a,b=struct.unpack_from('>II',rom,FT+8*n); L=lambda k:open('data/f/%03d.bin'%k,'rb').read()
        d=L(n) if b<=0xfe75fc else bytes(rom[a:b]); r=texko.patch(n,d,L); assert len(r)==len(d); putfile(n,r)
    # --- 선수 이름
    from lib import u
    def key(d,o):
        a=[hw(o+2*i,d) for i in range(3)]
        return '#%02x'%a[0] if 0<a[0]<0x51 else ''.join('' if c==0 else u(c) for c in a)
    def nm(v):
        if len(v)==1: return [0,M[v],0]
        if len(v)==2: return [M[v[0]],0,M[v[1]]]
        if len(v)==3: return [M[c] for c in v]
        return NM[v]
    d=bytearray(open('data/f/122.bin','rb').read()); b=0xea8%0x38
    for i in range(360): o=b+i*0x38; d[o:o+6]=W(*nm(NAMES[key(d,o)]))
    putfile(122,bytes(d))
    for i in range(-5,30): o=0x2a3218+i*0x38; rom[o:o+6]=W(*nm(NAMES[key(ROM,o)]))
    # 석세스 시합의 동료·상대 이름표(이름 3칸 + 음성 번호)
    for i in range(96): o=0x2acb80+12*i; rom[o:o+6]=W(*nm(NAMES[key(ROM,o)]))
    # 가짜 이름(3칸)
    for a,v in((0xf82c8,'야베'),(0xf82d0,'이카리')): rom[a:a+8]=W(*nm(v),0xffff)
    import voice; voice.apply(rom,M,0x149)
    import oplogo; va=pool[0][0]+7&~7; q=oplogo.make(va); assert va+len(q)<=pool[0][1]; lib[va-lib_asm.BASE:va-lib_asm.BASE+len(q)]=q; oplogo.patch(rom,va); print('오프닝 자막',hex(va),len(q),'pool 남음',pool[0][1]-va-len(q))
    rom[lo_:lo_+len(lib)]=lib; putfile(1,bytes(f1))
    struct.pack_into('>II',rom,0x10,*crc6102(rom))
    open(out,'wb').write(rom); print('끝 %x'%end[0],'글자',len(M),'빈칸',len(slots))
FILL=''.join(chr(x) for x in range(0xac00,0xd7a4) if (x-0xac00)%28 in(0,1,4,8,16,17,21) and ((x-0xac00)//28)%21 in(0,1,4,5,6,8,13,18,20) and (x-0xac00)//588 not in(1,4,8,10,13))
if __name__=='__main__': main(*sys.argv[1:])
