"""full.py in.st 이름 "명령..." : 명령을 다 누른 뒤 원래 해상도 한 장 shots/fu_이름.png, 상태 out/fu.st"""
import sys; sys.path.insert(0,'tools')
from emu import *
e=Emu(os.environ.get('ROM','out/ko.z64')); e.run(1); e.load(open('out/'+sys.argv[1],'rb').read()); e.run(2)
for c in sys.argv[3].split():
    if c[0]=='w': e.run(int(c[1:])); continue
    k,_,w=c.partition(':'); k,_,r=k.partition('*')
    for _ in range(int(r or 1)): e.press(k,3,int(w or 30))
im=e.image(); print(im.size); im.save('shots/fu_%s.png'%sys.argv[2])
if len(sys.argv)>4: open('out/'+sys.argv[4],'wb').write(e.save())
os._exit(0)
