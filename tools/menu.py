import sys; sys.path.insert(0,'tools')
from emu import *
def mont(ims,path,cols=4,s=(320,240)):
    M=Image.new('RGB',(cols*s[0],-(-len(ims)//cols)*s[1]))
    for i,m in enumerate(ims): M.paste(m.resize(s),(i%cols*s[0],i//cols*s[1]))
    M.save(path)
if __name__=='__main__':
    e=Emu(); ims=[]
    e.run(1500)
    for k in ['start']*4+['a']*8:
        e.press(k,4,90); ims.append(e.image())
    mont(ims,'shots/menu.png'); open('out/ram2.bin','wb').write(e.dump()); open('out/s_menu.st','wb').write(e.save()); os._exit(0)
