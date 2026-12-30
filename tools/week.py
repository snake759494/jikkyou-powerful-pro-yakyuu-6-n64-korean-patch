"""week.py in.st out.st : 석세스 대사를 a 로 넘기다 주간 메뉴(대본 포인터 0 이 이어짐)가 나오면 저장, shots/fu_out.png"""
import sys,time; sys.path.insert(0,'tools')
from emu import *
e=Emu(os.environ.get('ROM','out/ko.z64')); e.run(1); e.load(open('out/'+sys.argv[1],'rb').read()); e.run(2); t=time.time(); k=0
g=lambda a:int(e.ram[(a&0x7fffff)//4])
while time.time()-t<float(sys.argv[3] if len(sys.argv)>3 else 900):
    p=g(0x80232358); q=g(p) if p>>24==0x80 else 1
    if q==0:
        k+=1; e.run(20)
        if k>=8: break
    else: k=0; e.press('a',3,12)
open('out/'+sys.argv[2],'wb').write(e.save()); e.image().save('shots/fu_%s.png'%sys.argv[2][:-3]); print('됨' if k>=8 else '시간 초과',int(time.time()-t)); os._exit(0)
