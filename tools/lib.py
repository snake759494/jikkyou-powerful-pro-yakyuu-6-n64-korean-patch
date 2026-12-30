import struct,sys,os
sys.stdout.reconfigure(encoding="utf8")
sys.path.insert(0,'tools')
from tbl import T as G
ROM=open('data/orig.z64','rb').read()
def u(c):
    if c==0xffff: return '$'
    if c==0x4000: return '\\n'
    if 0x81<=c<=0x740 and c-1 in G: return G[c-1]
    if c==0x80: return '　'
    if c==0x800: return '~ '
    if 0x801<=c<0x900 and (c-0x801+0x80) in G: return '~'+G[c-0x801+0x80]
    return '{%04x}'%c
def dec(cs):
    return ''.join(u(c) for c in cs)
def hw(o,b=ROM): return b[o]<<8|b[o+1]
def b12(b,o,n,h=0):
    out=[]
    for i in range(n):
        p=o*2+h+i*3; v=0
        for k in range(3):
            if (p+k)>>1>=len(b): return out
            x=b[(p+k)>>1]; v=v<<4|(x>>4 if (p+k)%2==0 else x&15)
        out.append(v)
    return out
def u12(v): return u(v) if v>=0x80 and v<0xe00 else '{%03x}'%v

class HD(dict):
    """일본어 원문 대신 md5 앞 12자리를 열쇠로 쓰는 표"""
    def __init__(s,p): import json; super().__init__(json.load(open(p,encoding='utf8')))
    def __getitem__(s,k): import hashlib; return super().__getitem__(hashlib.md5(k.encode()).hexdigest()[:12])
