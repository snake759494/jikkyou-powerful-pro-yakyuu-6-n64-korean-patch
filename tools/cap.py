"""cap.py in.st "명령" : 명령 가운데 '=이름' 자리에서 rel/repo/docs/images/이름.png 저장(640x480)"""
import sys; sys.path.insert(0,'tools')
from emu import *
from PIL import Image
e=Emu(os.environ['ROM']); e.run(1); e.load(open('out/'+sys.argv[1],'rb').read()); e.run(2)
for c in sys.argv[2].split():
    if c[0]=='=': i=e.image().convert('RGB'); print(c,i.size); i.resize((640,480),Image.NEAREST).save('rel/repo/docs/images/%s.png'%c[1:]); continue
    k,w=c.split(':'); n=1
    if '*' in k: k,n=k.split('*'); n=int(n)
    for _ in range(n): e.press(k,3,int(w))
os._exit(0)
