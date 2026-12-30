"""boot.py rom : 처음부터 시합 첫 타석까지. 화면이 까맣게 멈추면 '멈춤'"""
import sys; sys.path.insert(0,'tools')
from emu import *
import numpy as np
e=Emu(sys.argv[1]); e.run(1500)
for k,w in [('start',90)]*4+[('a',90)]*4+[('a',120)]*3+[('a',150)]*2+[('a',200),('a',60)]: e.press(k,3,w)
e.run(300); im=np.array(e.image()); print(sys.argv[1],'멈춤' if im.max()<30 else '정상',flush=True)
if len(sys.argv)>2: open(sys.argv[2],'wb').write(e.save())
os._exit(0)
