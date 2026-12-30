"""번역용 원문 목록 tr/src_story.txt, tr/src_est.txt 와 ids.json"""
import sys; sys.path.insert(0,'tools')
import json,re
import script,escript
from lib import *
def sj(t):  # 표시
    s=''
    for c in t:
        if c==0x4000 or c==0x800 and True: s+='/'
        elif c==0: s+='_'
        else: s+=u(c)
    return s
def run(P,name,ins,brk,txt,LS):
    ids={}; lines=[]; n=0; par=None; gap=False
    for p in P:
        if p[0] in LS: gap=True
        if p[1]==0:
            s=txt(p[3])
            if s=='' : continue
            if gap and lines and lines[-1]!='': lines.append('')
            gap=False
            if s in ids: 
                lines.append('=%s'%s); continue
            n+=1; ids[s]=n; lines.append('%d %s'%(n,s))
        elif p[1] in ins: lines.append(ins[p[1]])
        elif p[1] in brk: gap=True
    # 중복만 이어지는 단락 줄이기
    out=[]; 
    for para in '\n'.join(lines).split('\n\n'):
        L=para.split('\n')
        if all(l[0] in '=[' for l in L if l): continue
        L=[l for i,l in enumerate(L) if not(i and l==L[i-1])]
        out.append('\n'.join(L))
    open('tr/src_%s.txt'%name,'w',encoding='utf8').write('\n\n'.join(out)+'\n')
    json.dump(ids,open('tr/ids_%s.json'%name,'w',encoding='utf8'),ensure_ascii=False)
    print(name,n,sum(len(s) for s in ids),len('\n\n'.join(out)))
def t12(t): return ''.join('/' if c==0x800 else '_' if c==0 else u12(c) for c in t)
def t16(t): return ''.join('/' if c==0x4000 else '_' if c==0 else u(c) for c in t)
if __name__=='__main__':
    run(script.parse(),'story',{0x2c:'[이름]',0x2a:'[수]',0x2d:'[나]',0x2e:'[어미]',0x35:'[여친]',0x34:'[여친]'},(7,8,0xa),t12,script.LS)
    run(escript.parse(),'est',{0x2b:'[이름]',0x2a:'[수]',0x2c:'[팀]',0x2d:'[2d]',0x2e:'[2e]',0x30:'[30]'},(7,8,0xa),t16,escript.LS)

    # 묶음 나누기
    import os
    os.makedirs('tr/in',exist_ok=True); os.makedirs('tr/ko',exist_ok=True)
    T=open('tr/src_story.txt',encoding='utf8').read().split('\n\n'); tot=sum(len(p) for p in T); N=8; acc=0; B=[[] for _ in range(N)]
    for p in T: B[min(N-1,acc*N//tot)].append(p); acc+=len(p)
    for i,b in enumerate(B): open('tr/in/s%d.txt'%i,'w',encoding='utf8').write('\n\n'.join(b)+'\n')
    open('tr/in/e0.txt','w',encoding='utf8').write(open('tr/src_est.txt',encoding='utf8').read())
