"""새 롬의 석세스 대본을 다시 해석해 원본과 명령이 하나하나 맞는지, 정렬·라벨을 확인"""
import sys; sys.path.insert(0,'tools')
import script as S, struct, collections
z=open(sys.argv[1],'rb').read(); a,b=struct.unpack_from('>II',z,0x2a710+229*8); G=z[a&0x7fffffff:b]
P=S.parse(); L0=list(S.LAB); L2=[struct.unpack_from('>I',G,S.TB+4*i)[0]&0xffffff for i in range(len(L0))]
S.F=G; LS=set(L2); o=0; out=[]
while len(out)<len(P):
    pv=P[len(out)-1][1] if out else 8
    if o&2 and G[o]==0 and G[o+1]==0 and pv in(8,0xa): 
        i=len(out)
        if not(P[i][1]==0 and P[i][2]==0): o+=2; continue
    s=o; op=G[o+1]; par=G[o]; o+=2
    if op==0: t,o=S.text(o)
    else: o+=2*S.ARG[op]
    out.append((s,op,par))
    i=len(out)-1
    if out[i][1:]!=P[i][1:3]: print('어긋남',i,hex(P[i][0]),hex(s),out[i],P[i][1:3]); break
if __name__=='__main__':
    print(len(out),len(P))
    for i in (7288,7294,7301,7304,7318,7372,7374,7388,7391):
        if i<len(out): print(i,hex(P[i][0]),hex(out[i][0]))
    n=len(out); print('끝(8) 다음 정렬 원본',collections.Counter(P[i][0]&3 for i in range(1,n) if P[i-1][1]==8),'새',collections.Counter(out[i][0]&3 for i in range(1,n) if P[i-1][1]==8))
    print('라벨 정렬',collections.Counter(l&3 for l in L0),collections.Counter(l&3 for l in L2))
    if n<len(P):
        for j in range(n-4,n+2): print(j,P[j][:3],P[j][3][:12],out[j] if j<n else '')
        print(G[out[n-3][0]:out[n-1][0]+8].hex(' ',2)); print(S.__dict__['F'] is G)
