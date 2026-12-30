"""m3d.py : F3DEX2 디스플레이 리스트가 든 파일을 찾아 모델(DL 묶음)마다 xy 투영 선 그림"""
import sys,struct,glob,os
import numpy as np
from PIL import Image,ImageDraw
def dls(d):
    a=np.frombuffer(d[:len(d)&~7],'>u4').astype(np.int64); L=[]; cur=[]
    i=0
    for i in range(0,len(a),2):
        op=int(a[i])>>24
        if op==1 and (a[i]&0xf00f01)==0 and int(a[i+1])>>24 in range(1,16) and i+2<len(a): cur.append(('v',i*4,int(a[i])>>12&255,(int(a[i])&255)//2,int(a[i+1])))
        elif op in(5,6) and cur: cur.append(('t',i*4,int(a[i]),int(a[i+1])))
        elif op==0xdf and cur: L.append(cur); cur=[]
        elif op==0xfa and True: cur.append(('c',i*4,int(a[i+1])))
    return [c for c in L if any(x[0]=='v' for x in c) and any(x[0]=='t' for x in c)]
def tris(d,c):
    B=[None]*64; col=(200,200,0); T=[]
    for x in c:
        if x[0]=='c': col=(x[2]>>24,x[2]>>16&255,x[2]>>8&255)
        elif x[0]=='v':
            o=x[4]&0xffffff
            for k in range(x[2]):
                p=o+16*k
                if p+16<=len(d): B[x[3]-x[2]+k]=struct.unpack('>3h',d[p:p+6])+tuple(d[p+12:p+16])
        else:
            for w in ((x[2],) if x[2]>>24==5 else (x[2],x[3])):
                q=[B[(w>>s&255)//2&63] for s in (16,8,0)]
                if all(q): T.append((q,col))
    return T
if __name__=='__main__':
    for f in sorted(glob.glob('data/f/*.bin')):
        d=open(f,'rb').read(); L=dls(d)
        if L: print(f[-7:-4],len(d),len(L),[sum(1 for x in c if x[0]=='t') for c in L][:20])
