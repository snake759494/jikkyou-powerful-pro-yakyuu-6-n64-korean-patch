from lib import *
SEG={'boot':(0x1000,0x80000400,0x2ead0),'main':(0x315b0,0x80103e40,0x76660),
'A':(0xa7c10,0x801ed850,0xa910),'B':(0xb2520,0x801f81a0,0xa8f0),'C':(0xbce10,0x801f81a0,0x3730),'D':(0xc0540,0x801f81a0,0x3a1a0),
'E':(0xfa6e0,0x801ed850,0x90230),'F':(0x18a910,0x801ed850,0x8fa80),'G':(0x21a390,0x801ed850,0xb7f0),'H':(0x225b80,0x801ed850,0xfe70),
'I':(0x2359f0,0x801ed850,0x1acc0),'J':(0x2506b0,0x801ed850,0xc920),'K':(0x25cfd0,0x801ed850,0xc060),'L':(0x269030,0x801ed850,0x1c720),
'M':(0x285750,0x801f81a0,0xf1d0),'N':(0x294920,0x801ed850,0xf8b0),'O':(0x2a41d0,0x801ed850,0x6ad0),'P':(0x2aaca0,0x801ed850,0x1ee0)}
def seg_of(o):
    for k,(a,b,n) in SEG.items():
        if a<=o<a+n: return k
def v2r(v,frm=None):
    L=[(k,v-b+a) for k,(a,b,n) in SEG.items() if b<=v<b+n]
    if frm:
        s=[x for x in L if x[0]==frm]
        if s: return s
        # B,C,D,M 은 A 와 함께 올라간다
        if frm in 'BCDM': 
            s=[x for x in L if x[0] in('A','main','boot')]
            return s
        if frm=='A': return [x for x in L if x[0] in('B','C','D','M','main','boot')]
        if frm not in('main','boot'): return [x for x in L if x[0] in('main','boot')]
    return L
def okc(c): 
    if c in(0x4000,0x0,0x800,0x80): return True
    c&=0xfff
    return 1<=c<=0x740 or 0x801<=c<0x900
def rdstr(o,lim=600):
    L=[]
    while len(L)<lim and o+2<=len(ROM):
        c=hw(o); o+=2; L.append(c)
        if c==0xffff: return L
        if not okc(c): return None
    return None
def refs():
    R={}
    for k,(a,b,n) in SEG.items():
        hi={}
        for o in range(a,a+n,4):
            w=struct.unpack_from('>I',ROM,o)[0]
            if 0x80000400<=w<0x80290000 and not w&1:
                for s,t in v2r(w,k): R.setdefault(t,[]).append(('p',o))
            op=w>>26; rs=w>>21&31; rt=w>>16&31; im=w&0xffff; sx=im-65536 if im&0x8000 else im
            if op==15: hi[rt]=(im<<16,o)
            elif op==9 and rs in hi and o-hi[rs][1]<=0x80:
                v=(hi[rs][0]+sx)&0xffffffff
                if not v&1:
                    for s,t in v2r(v,k): R.setdefault(t,[]).append(('i',hi[rs][1],o))
    return R
