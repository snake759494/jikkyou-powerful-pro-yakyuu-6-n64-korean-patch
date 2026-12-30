"""새 롬으로 석세스 이름판까지 → out/k_suc.st, 이름 입력 뒤 이야기 시작 → out/k4.st"""
import sys,os; sys.path.insert(0,'tools')
from emu import *
e=Emu(os.environ.get('ROM','out/ko.z64')); e.run(1500)
for k,w in [('start',90)]*4+[('down',20)]+[('a',120)]*6+[('a',100)]: e.press(k,3,w)
open('out/k_suc.st','wb').write(e.save()); os._exit(0)
