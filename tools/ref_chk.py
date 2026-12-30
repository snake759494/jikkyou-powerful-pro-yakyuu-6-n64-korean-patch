"""직접 주소 검증: 새 롬의 각 직접 주소가 원본과 같은 명령열을 가리키는지(글자 내용 빼고 명령 6개 비교)"""
import sys; sys.path.insert(0,'tools')
import script as S,scrref,struct,estref,escript as T
z=open(sys.argv[1],'rb').read(); a,b=struct.unpack_from('>II',z,0x2a710+229*8); G=z[a:b]; n=bad=0
W=lambda o:struct.unpack_from('>I',z,o)[0]
def two(o,q): l=W(q)&0xffff; return (((W(o)&0xffff)<<16)+(l-0x10000 if l&0x8000 else l))&0xffffffff
O=S.F
def ops(F,o,k=6):
    S.F=F; L=[]
    while len(L)<k:
        op=F[o+1]; L.append((op,F[o])); 
        if op in(8,0xa): break
        o=S.text(o+2)[1] if op==0 else o+2+2*S.ARG[op]
    return L
ALL=[(scrref.W(o)&0xffffff,W(o)&0xffffff) for o in scrref.words()]+[(v,two(o,q)&0xffffff) for o,q,v in scrref.codeptrs()]
for v,m in ALL:
    n+=1
    if ops(O,v)!=ops(G,m): bad+=1; print(hex(v),hex(m),ops(O,v),ops(G,m))
print('석세스 직접 주소',n,'틀림',bad)
R=estref.R
def eops(F,o,k=6):
    h=lambda x:struct.unpack_from('>H',F,x)[0]; L=[]
    while len(L)<k:
        op=h(o); L.append((op,h(o+2) if op==0 else 0))
        if op in(8,0xa): break
        if op==0:
            o+=4
            while h(o)!=0xffff: o+=2
            o+=2
        else: o+=2+2*T.ARG[op]
    return L
w,p=estref.refs(); LD=T.D; n=bad=0
for v,m in [(v,W(o)-LD) for o,v in w]+[(v,two(o,q)-LD) for o,q,v,k in p if k==9]: n+=1; bad+=eops(R,v)!=eops(z,m)
print('페넌트 직접 주소',n,'틀림',bad)
