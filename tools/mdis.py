"""mdis.py <ram.bin> <vaddr> [n] | x <ram> <lo> <len> : lui 참조 | c <ram> <addr> : jal"""
import sys,struct
from capstone import *
md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS64|CS_MODE_BIG_ENDIAN)
def dis(d,v,n):
    o=v&0x7fffff
    for k in range(n):
        w=d[o+4*k:o+4*k+4]; i=next(md.disasm(w,v+4*k),None)
        yield v+4*k,struct.unpack('>I',w)[0],(i.mnemonic+' '+i.op_str) if i else '.word '+w.hex()
def xref(d,lo,n,end=0x340000):
    W=struct.unpack('>%dI'%(end//4),d[:end]); hi={}; R=[]
    for i,w in enumerate(W):
        op=w>>26; rs=w>>21&31; rt=w>>16&31; im=w&0xffff; s=im-65536 if im&0x8000 else im
        if op==15: hi[rt]=(im<<16,i)
        elif op==0 and w&63==0x21:
            q=hi.get(rs) or hi.get(rt)
            if q and i-q[1]<40: hi[w>>11&31]=q
        elif rs in hi and i-hi[rs][1]<64 and op in(8,9,32,33,35,36,37,40,41,43,49,57,55,63):
            x=(hi[rs][0]+s)&0xffffffff
            if lo<=x<lo+n: R.append((0x80000000+i*4,op,x))
            if op==9: hi[rt]=(x,i) if 0 else hi.get(rt,(0,-999)) if rt!=rs else hi[rs]
    return R
if __name__=='__main__':
    a=sys.argv; sys.stdout.reconfigure(encoding="utf8")
    if a[1]=='x':
        d=open('out/%s.bin'%a[2],'rb').read()
        for r in xref(d,int(a[3],16),int(a[4],16)): print('%x op%x %x'%r)
    elif a[1]=='c':
        d=open('out/%s.bin'%a[2],'rb').read(); t=0x0c000000|((int(a[3],16)>>2)&0x3ffffff)
        print([hex(0x80000000+i) for i in range(0,0x340000,4) if struct.unpack_from('>I',d,i)[0]==t])
    else:
        d=open('out/%s.bin'%a[1],'rb').read()
        for v,w,s in dis(d,int(a[2],16),int(a[3]) if len(a)>3 else 60): print('%08x %s'%(v,s))
