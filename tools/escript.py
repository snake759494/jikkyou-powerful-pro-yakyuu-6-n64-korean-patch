from seg import *
import collections
A0,TB,NL=0x15fdf8,0x1775d0,1788
D=0x801ed850-0xfa6e0
LAB=[struct.unpack_from('>I',ROM,TB+4*i)[0]-D for i in range(NL)]; LS=set(LAB)
ARG={i:0 for i in range(0x45)}
for i in(3,4,9,0xa,0xb,0xc,0x2a,0x2c,0x2d,0x2e,0x2f,0x30,0x32,0x35,0x36,0x37,0x38,0x39,0x3a,0x3f,0x43,0x44): ARG[i]=1
ARG[0xd]=2
for i in range(0xe,0x1c): ARG[i]=3
for i in range(0x1c,0x2a): ARG[i]=2
def parse():
    o=A0; out=[]
    while o<TB:
        op=hw(o)
        if op==0 and o&2 and out and out[-1][1] in(8,0xa) and (o+2 in LS or o+2>=TB or hw(o+2)!=1 or 0<hw(o+4)<0x45): o+=2; continue
        s=o; o+=2
        if op>=0x45: raise Exception('bad %x at %x'%(op,s))
        if op==0:
            t=[]; p=hw(o); o+=2
            while hw(o)!=0xffff: t.append(hw(o)); o+=2
            o+=2; out.append((s,0,p,t))
        else:
            n=ARG[op]; out.append((s,op,0,[hw(o+2*i) for i in range(n)])); o+=2*n
    return out
if __name__=='__main__':
    try: P=parse()
    except Exception as e: print(e); raise SystemExit
    at={p[0] for p in P}; print(len(P),'off',[hex(l) for l in LAB if l not in at][:20],sum(l not in at for l in LAB))
    tx=[p for p in P if p[1]==0]; print('texts',len(tx),'uniq',len({tuple(t[3]) for t in tx}),'chars',sum(len(x) for x in {tuple(t[3]) for t in tx}))
    with open('out/estory.txt','w',encoding='utf8') as f:
        for p in P:
            if p[0] in LS: f.write('@%d\n'%LAB.index(p[0]))
            f.write('%x|%d|%s\n'%(p[0],p[2],dec(p[3])) if p[1]==0 else '  %02x %s\n'%(p[1],' '.join(map(str,p[3]))))
