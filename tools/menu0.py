"""menu0.py : ko.z64 로 메인 메뉴까지 -> out/m0.st"""
import sys; sys.path.insert(0,'tools')
from emu import *
e=Emu(os.environ.get('ROM','out/ko.z64')); e.run(1500)
for k,w in [('start',90)]*3: e.press(k,3,w)
e.run(60); e.image().save('shots/m0.png'); open('out/m0.st','wb').write(e.save()); os._exit(0)
