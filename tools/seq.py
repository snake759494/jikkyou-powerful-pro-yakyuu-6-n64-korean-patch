"""seq.py in.st 이름 "명령": 명령마다 2배 크기 그림을 한 장으로 (shots/sq_이름.png, 3열), 상태 out/sq_이름.st"""
import sys; sys.path.insert(0,'tools')
from emu import *
from PIL import Image
e=Emu(os.environ.get('ROM','out/ko.z64')); e.run(1); e.load(open('out/'+sys.argv[1],'rb').read()); e.run(2); I=[]
for c in sys.argv[3].split():
    s=c[-1]=='!'; c=c.rstrip('!')
    if c[0]=='w': e.run(int(c[1:]))
    else:
        k,_,w=c.partition(':'); k,_,r=k.partition('*')
        for _ in range(int(r or 1)): e.press(k,3,int(w or 30))
    if s: I.append(e.image())
I=[i.resize((640,474),0) for i in I]; n=max(1,min(3,len(I)))
m=Image.new('RGB',(644*n,478*((len(I)+n-1)//n)))
for i,x in enumerate(I): m.paste(x,(i%n*644,i//n*478))
m.save('shots/sq_%s.png'%sys.argv[2]); open('out/sq_%s.st'%sys.argv[2],'wb').write(e.save()); os._exit(0)
