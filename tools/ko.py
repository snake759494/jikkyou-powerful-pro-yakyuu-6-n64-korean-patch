"""한글 코드표와 부호화. code(c)=글자코드, 반각은 0x800|n"""
import sys,re,json,collections,glob
sys.path.insert(0,'tools')
TAGS=['은','이','을','과','로','아','이다']
TAG=re.compile(r'\{(은|이다|이|을|과|로|아)\}')
SP=0x8fe
H={}
for i in range(26): H[chr(65+i)]=0x8a1+i
for i in range(10): H[chr(48+i)]=0x8bb+i
for c,v in zip('?!',(0x8c5,0x8c6)): H[c]=v
H.update({'-':0x8a9+0x20,'/':0x8ce,'(':0x8d1,')':0x8d2,'[':0x8d3,']':0x8d4,'·':0x8cd,'「':0x8cf,'」':0x8d0,'↓':0x8d8,'↑':0x8d9,'←':0x8da,'→':0x8db,'▲':0x8dc,'▼':0x8dd,'※':0x8de,'♥':0x8ff})
FREE_H="abcdefghijklmnopqrstuvwxyz.,:;'\"~%+=#&<>*@_"          # 0x801~ 가나 반각 자리에 새로 그린다
for i,c in enumerate(FREE_H): H[c]=0x801+i
del H['_']
FULL={'♡':0x17f,'♪':0x660,'△':0x565,'▽':0x566,'▷':0x567,'◁':0x568,'●':0x15e,'★':0x162,'■':0x15f}
KEEP={0x565,0x566,0x567,0x568,0x660}
LIBG=range(0x51,0x81)
def load(p):
    D={}
    for l in open(p,encoding='utf8').read().split('\n'):
        m=re.match(r'(\d+)[ \t](.*)$',l)
        if m: D[int(m[1])]=m[2].rstrip('\r')
    return D
def story():
    A={}
    for i in range(8): A.update(load('tr/ko/s%d.txt'%i))
    return A
def cstr():
    D={}
    for p in sorted(glob.glob('tr/cs?.txt')):
        for l in open(p,encoding='utf8'):
            l=l.rstrip('\n')
            if l and l[0]!='#': a,t=l.split('|',1); D[int(a,16)]=t
    return D
from lib import HD
NAMES=HD('meta/names.json')
def isk(c): return '가'<=c<='힣'
# 이름에 흔한 글자(이름 입력용)
EXTRA='읏캬먀뮤쿄뱌퍄듀뵤렐슐롬곽금길김나남노단담도동류마맹명모목문민박반방배백범변복봉빈사상서석선설성소송수숙순승시신심안양엄여연염영예오옥온왕용우원위유육윤은을음이인임자장재전정제조주준중지진찬창채천철최추춘충치탁태택평표풍필하학한함해향허헌혁현형혜호홍화환황회효후훈휘휴희균근기규귀경강구국권관광교건걸겸결갑각란람랑래량려련렬령례록룡루률륜륵린림립라락로룰리빛별샘솔솜슬아름봄늘달새미누들꽃잎찬율율늬숲해퀸킹톰잭폴샘짱뽀삐쿠키콩탱뚱똘쎄쏘깡꺽꼼꾸끼냥녕놀뉴닉덕돌둥딘똥래렉롤릭맥맹멍몽묵뭉믹밍밤뱅번벅벤볼붐빅빙빡뽕뿡삭산살삼색샤샷섬셀셜쇼숀쉬슛스썬쓰앤앨얀얼엘옹완욱운웅월융익일잎잭쟁젤존좀죠쥬짐쨩찌차챔척초총춤츄층칠칸캉캐컹켄코쿤퀴크클킴타탄탐탑터텍톡통투튼틴팔팡패팬펭펀포폭푸품프핀핏핑한할합핫행헐헬호혼홀휼흑흔흥힘'
def build_map():
    cs=cstr(); st=story(); es=load('tr/ko/e0.txt')
    C=collections.Counter()
    for t in list(st.values())+list(es.values()): C.update(c for c in TAG.sub('',t) if isk(c))
    P=[]  # 경기 중 문자열에 쓰이는 글자 → 0x81~0x120
    pri=''.join(t for a,t in sorted(cs.items()) if 0x20e000<=a<0x20f100 or 0x8e460<=a<0x8e600)
    for c in pri:
        if isk(c) and c not in P: P.append(c)
    npri=len(P)
    A=set(C)
    for a,t in cs.items():
        if not 0x92240<=a<0x93000: A|={c for c in t if isk(c)}
    N=set()
    for v in NAMES.values():
        if len(v)<=3: A|=set(v)
    for t in TAGS: A|={c for c in t}
    A|=set('은는이가을를과와으로아야')
    A|=set(P)
    for c,_ in C.most_common():
        if len(P)>=160: break
        if c not in P: P.append(c)
    M={c:0x81+i for i,c in enumerate(P[:160])}
    four=sorted({v for v in NAMES.values() if len(v)>3})
    slots=[c for c in range(0x181,0x6c1) if c not in KEEP]
    rest=sorted(c for c in A if c not in M)
    for c in rest: M[c]=slots.pop(0)
    return M,four,slots,npri,A
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8')
    M,four,slots,npri,A=build_map(); ex=[c for c in dict.fromkeys(EXTRA) if c not in M and isk(c)]
    print('우선',npri,'전체',len(M),'남은 칸',len(slots),'네글자이름',len(four),'추가 이름글자',len(ex),''.join(ex))
