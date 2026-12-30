import sys,struct,os; sys.path.insert(0,'tools')
from klz import dec
r=open('data/orig.z64','rb').read()
FT=0x2a710
N=(0x2b6e0-FT)//8
def entry(n):
    a,b=struct.unpack_from('>II',r,FT+8*n); return a&0x7fffffff,b,a>>31
if __name__=='__main__':
    for n in range(N):
        a,b,c=entry(n)
        if b<=a: print(n,'-',end=' | '); continue
        t=[]
        try: d=dec(r[a:b],t) if c else r[a:b]
        except Exception as x: print(n,'ERR',x); continue
        open(f'data/f/{n:03d}.bin','wb').write(d)
        print('%d%s:%x %x->%x %s'%(n,'' if c else 'RAW',a,b-a,len(d),[(x[1],x[2]-x[0]) for x in t][:4]),end=' | ')
