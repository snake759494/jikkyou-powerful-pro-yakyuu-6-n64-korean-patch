"""thumb.py 이름 [열] : shots/이름_*.png를 줄여 한 장으로 (shots/th.png)"""
import sys,glob,re
from PIL import Image
f=sorted(glob.glob('shots/%s_*.png'%sys.argv[1]),key=lambda p:int(re.findall(r'(\d+)\.png',p)[0])); c=int(sys.argv[2]) if len(sys.argv)>2 else 3
I=[Image.open(p) for p in f]; I=[i.resize((i.width//2,i.height//2),Image.LANCZOS) for i in I]; w=max(i.width for i in I); h=max(i.height for i in I)
m=Image.new('RGB',(w*min(c,len(I)),h*((len(I)+c-1)//c)))
for k,i in enumerate(I): m.paste(i,(k%c*w,k//c*h))
m.save('shots/th.png'); print(len(I),m.size)
