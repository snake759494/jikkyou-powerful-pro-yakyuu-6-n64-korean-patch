from lib import *
import collections
F=open('data/f/229.bin','rb').read()
TB=0x57cf0
LAB=[]; o=TB
while F[o]==3: LAB.append(struct.unpack_from('>I',F,o)[0]&0xffffff); o+=4
TBE=o
ARG={i:0 for i in range(0x4c)}
ARG[0xa]=ARG[0xb]=1; ARG[0xd]=2
for i in range(0xe,0x1b): ARG[i]=3
ARG[0x1b]=3
for i in range(0x1c,0x2a): ARG[i]=2
for i in(0x2a,0x2b,0x43): ARG[i]=1
# 분기 라벨이 들어가는 인자 번호
JMP={0xa:0,0xb:0,0xd:1}; JMP.update({i:2 for i in range(0xe,0x1b)}); JMP[0x1b]=2
def text(o):
    L=[];h=0
    while True:
        p=o*2+h; v=0
        for k in range(3):
            x=F[(p+k)>>1]; v=v<<4|(x>>4 if (p+k)%2==0 else x&15)
        h+=3
        if v==0xfff: break
        L.append(v)
    e=o+(h+1)//2; e+=e&1
    return L,e
LS=set(LAB)
def parse():
    o=0; out=[]
    while o<TB:
        if o&2 and hw(o,F)==0 and (not out or out[-1][1] in(8,0xa,0xc,5,6,7) or o+2 in LS): o+=2; continue
        s=o; op=F[o+1]; par=F[o]; o+=2
        if op>=0x4c: raise Exception('bad op %x at %x'%(op,s))
        if op==0:
            t,o=text(o); out.append((s,op,par,t))
        else:
            n=ARG[op]; out.append((s,op,par,[hw(o+2*i,F) for i in range(n)])); o+=2*n
    return out
if __name__=='__main__':
    P=parse(); at={p[0] for p in P}
    print(len(P),'labels off boundary',sum(l not in at for l in LAB),len(LAB))
    C=collections.Counter(p[1] for p in P); print({hex(k):v for k,v in C.items()})
    tx=[p for p in P if p[1]==0]; print('texts',len(tx),'uniq',len({tuple(t[3]) for t in tx}),'chars',sum(len(t[3]) for t in tx), 'uniqchars',sum(len(x) for x in {tuple(t[3]) for t in tx}))
    cc=collections.Counter(c for t in tx for c in t[3] if u12(c)[0]=='{'); print({hex(k):v for k,v in sorted(cc.items())})
    bad=[p for p in P if p[1] in JMP and p[3][JMP[p[1]]]>=len(LAB)]; print('badjump',len(bad))
    print(collections.Counter(p[2] for p in tx))
