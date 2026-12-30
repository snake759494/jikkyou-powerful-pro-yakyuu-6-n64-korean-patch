"""rdis.py seg romlo romhi"""
from seg import *
from mdis import dis
k,a,b=sys.argv[1],int(sys.argv[2],16),int(sys.argv[3],16); A,B,n=SEG[k]
class D:
    pass
from capstone import *
md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS64|CS_MODE_BIG_ENDIAN); h={}
for o in range(a,b,4):
    w=struct.unpack_from('>I',ROM,o)[0]; i=next(md.disasm(ROM[o:o+4],o-A+B),None); op=w>>26; rs=w>>21&31; rt=w>>16&31; m=w&0xffff; s=m-65536 if m&0x8000 else m; x=''
    if op==15: h[rt]=m<<16
    elif rs in h and op in(9,32,33,35,36,37,40,41,43,49,57):
        x='  ; %x'%(h[rs]+s)
        if op==9 : h.pop(rt,0)
    print('%x %x %s%s'%(o,o-A+B,(i.mnemonic+' '+i.op_str) if i else '.word %08x'%w,x))
