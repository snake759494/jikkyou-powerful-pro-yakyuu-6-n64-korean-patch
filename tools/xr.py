"""xr.py <vaddr lo> <len> [seg...] : 세그먼트별 참조"""
from seg import *
lo=int(sys.argv[1],16); n0=int(sys.argv[2],16); ss=sys.argv[3:] or list(SEG)
for k in ss:
    a,b,n=SEG[k]; h={}
    for o in range(a,a+n,4):
        w=struct.unpack_from('>I',ROM,o)[0]; op=w>>26; rs=w>>21&31; rt=w>>16&31; m=w&0xffff; s=m-65536 if m&0x8000 else m
        if op==15: h[rt]=(m<<16,o)
        elif op==0 and w&63==0x21:
            q=h.get(rs) or h.get(rt)
            if q and o-q[1]<0x40: h[w>>11&31]=q
        elif rs in h and o-h[rs][1]<0x80 and op in(9,13,32,33,35,36,37,40,41,43,49,57):
            v=h[rs][0]+(s if op!=13 else m)
            if lo<=v<lo+n0: print(k,'rom%x'%o,'v%x'%(b+o-a),'op',op,'%x'%v)
