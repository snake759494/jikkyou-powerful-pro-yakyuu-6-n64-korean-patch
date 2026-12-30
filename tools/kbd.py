"""한글 조합 이름 입력판. 롬 0x2fad0(RAM 0x800c98e0) 덧씌움을 통째로 새로 만든다. 크기 0x1ae0 -> 최대 0x2800"""
import struct
from lib_asm import asm,hi,lo
ZB=0x800c98e0; ZL=0x2800
CHO='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
JUNG='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
JAMO=CHO+JUNG
JONG=['']+list('ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ')
SPL={'ㄳ':'ㄱㅅ','ㄵ':'ㄴㅈ','ㄶ':'ㄴㅎ','ㄺ':'ㄹㄱ','ㄻ':'ㄹㅁ','ㄼ':'ㄹㅂ','ㄽ':'ㄹㅅ','ㄾ':'ㄹㅌ','ㄿ':'ㄹㅍ','ㅀ':'ㄹㅎ','ㅄ':'ㅂㅅ'}
VC=['ㅗㅏㅘ','ㅗㅐㅙ','ㅗㅣㅚ','ㅜㅓㅝ','ㅜㅔㅞ','ㅜㅣㅟ','ㅡㅣㅢ','ㅏㅣㅐ','ㅑㅣㅒ','ㅓㅣㅔ','ㅕㅣㅖ','ㅘㅣㅙ','ㅝㅣㅞ']
ROWS=['ㄱㄴㄷㄹㅁㅏㅑㅓㅕㅐ','ㅂㅅㅇㅈㅊㅗㅛㅜㅠㅔ','ㅋㅌㅍㅎ ㅡㅣㅒㅖㅢ','ㄲㄸㅃㅆㅉㅘㅙㅚㅝㅞ','     ㅟ']
def code(k,V):
    D=k=='D'
    st,base=(0x8023235c,0x1104) if D else (0x801f8160,0x1634)
    f=dict(full=0x801fb74c,idx=0x801fb7b0,adv=0x801fb890,typ=0x801fbb58,dele=0x801fbce4,res=0x801fc56c,beep=0x801fc628,ok=0x801fc610,pg=0x801fb250,w=0xc) if D else \
      dict(full=0x801f4dc8,idx=0x801f4e2c,adv=0x801f4efc,typ=0x801f51b4,dele=0x801f5338,res=0x801f65dc,beep=0x801f6684,ok=0x801f6680,pg=0x801f4a24,w=4)
    G=V['G']; J0=V['J0']
    L=lambda n:'%s_%s'%(k,n)
    ldst=lambda r:f' lui {r},{hi(st)}\n lw {r},{lo(st)}({r})\n'
    # $s3=G $s4=struct+base $s5=buf, $s6=새 cho/jung/jong 등은 G의 임시칸 사용
    buf=(' lui $s5,0x801a\n addiu $s5,$s5,0x539c\n' if D else ' lw $s5,%d($s3)\n nop\n'%0) if D else f' addiu $s5,$s4,{0x7c-base}\n'
    pro=f'''
 addiu $sp,$sp,-0x30
 sw $ra,0x2c($sp)
 sw $s3,0x28($sp)
 sw $s4,0x24($sp)
 sw $s5,0x20($sp)
 sw $s6,0x1c($sp)
 sw $s7,0x18($sp)
 lui $s3,{hi(G)}
 addiu $s3,$s3,{lo(G)}
{ldst('$s4')} addiu $s4,$s4,{base}
{buf}'''
    epi='''
 lw $ra,0x2c($sp)
 lw $s3,0x28($sp)
 lw $s4,0x24($sp)
 lw $s5,0x20($sp)
 lw $s6,0x1c($sp)
 lw $s7,0x18($sp)
'''
    s=f'''
{L('key')}:
{pro}
 jal {L('chk')}
 nop
 lh $t0,0($s4)
 beqz $t0,{L('han')}
 move $s6,$v0
 beqz $s6,{L('orig')}
 nop
 jal {f['adv']}
 sb $zero,0($s3)
 andi $v0,$v0,0xffff
 bnez $v0,{L('no')}
 nop
{L('orig')}:
 jal {f['full']}
 nop
{epi}
 j {f['res']}
 addiu $sp,$sp,0x30
{L('no')}:
{epi}
 addiu $a0,$zero,0x261
 j {f['beep']}
 addiu $sp,$sp,0x30
{L('yes')}:
{epi}
 j {f['ok']}
 addiu $sp,$sp,0x30
{L('han')}:
 lh $t0,0x18($s4)
 lw $t1,{f['w']}($s1)
 sll $t2,$t0,1
 addu $t2,$t2,$t0
 sll $t2,$t2,4
 lw $t1,0x58($t1)
 lh $t0,0x14($s4)
 addu $t2,$t2,$t1
 sll $t0,$t0,2
 addu $t2,$t2,$t0
 lhu $t0,-4($t2)
 andi $t0,$t0,0xfff
 addiu $s7,$t0,{-J0}
 sltiu $t0,$s7,40
 beqz $t0,{L('no')}
 nop
 beqz $s6,{L('new')}
 lbu $t1,8($s3)
 lbu $t2,9($s3)
 lbu $t3,10($s3)
 ori $t9,$zero,0xff
 sltiu $t0,$s7,19
 beqz $t0,{L('vow')}
 nop
 # 자음
 bne $t2,$t9,{L('c1')}
 nop
 # 초성만 있음: 같은 글자면 된소리
 bne $t1,$s7,{L('new')}
 lui $t4,0x0000
 ori $t5,$zero,0x1289
 srlv $t5,$t5,$t1
 andi $t5,$t5,1
 beqz $t5,{L('new')}
 nop
 b {L('try')}
 addiu $t1,$t1,1
{L('c1')}:
 beq $t1,$t9,{L('new')}
 nop
 bnez $t3,{L('c2')}
 lui $t4,{hi(V['C2J'])}
 addu $t4,$t4,$s7
 lbu $t3,{lo(V['C2J'])}($t4)
 beqz $t3,{L('new')}
 nop
 b {L('tryc')}
 nop
{L('c2')}:
 lui $t4,{hi(V['JSP'])}
 addiu $t4,$t4,{lo(V['JSP'])}
 addiu $t5,$zero,1
{L('c3')}:
 sll $t6,$t5,1
 addu $t6,$t6,$t4
 lbu $t7,0($t6)
 bne $t7,$t3,{L('c4')}
 lbu $t7,1($t6)
 bne $t7,$s7,{L('c4')}
 nop
 b {L('tryc')}
 move $t3,$t5
{L('c4')}:
 addiu $t5,$t5,1
 slti $t6,$t5,28
 bnez $t6,{L('c3')}
 nop
 b {L('new')}
 nop
{L('vow')}:
 addiu $s7,$s7,-19
 beq $t2,$t9,{L('v1')}
 nop
 beq $t1,$t9,{L('newv')}
 nop
 bnez $t3,{L('split')}
 lui $t4,{hi(V['VC'])}
 addiu $t4,$t4,{lo(V['VC'])}
{L('v2')}:
 lbu $t5,0($t4)
 beq $t5,$t9,{L('newv')}
 lbu $t6,1($t4)
 bne $t5,$t2,{L('v3')}
 nop
 bne $t6,$s7,{L('v3')}
 nop
 b {L('try')}
 lbu $t2,2($t4)
{L('v3')}:
 b {L('v2')}
 addiu $t4,$t4,3
{L('v1')}:
 b {L('try')}
 move $t2,$s7
{L('newv')}:
 b {L('new')}
 addiu $s7,$s7,19
{L('tryc')}:
 jal {L('set')}
 nop
 beqz $v0,{L('new')}
 nop
 b {L('yes')}
 nop
{L('try')}:
 jal {L('set')}
 nop
 beqz $v0,{L('no')}
 nop
 b {L('yes')}
 nop
{L('split')}:
 # 받침을 떼어 다음 글자 첫소리로
 lui $t4,{hi(V['JSP'])}
 addiu $t4,$t4,{lo(V['JSP'])}
 sll $t6,$t3,1
 addu $t6,$t6,$t4
 lbu $s6,1($t6)
 # 뒤 글자가 글꼴에 있는지 먼저 본다
 sb $t1,11($s3)
 sb $t2,12($s3)
 lbu $t0,0($t6)
 sb $t0,13($s3)
 move $t1,$s6
 move $t2,$s7
 jal zlook
 move $t3,$zero
 beqz $v0,{L('no')}
 nop
 jal {f['adv']}
 nop
 andi $v0,$v0,0xffff
 bnez $v0,{L('no')}
 lbu $t1,11($s3)
 lbu $t2,12($s3)
 jal {L('set')}
 lbu $t3,13($s3)
 # 새 칸: 원래 쓰기 루틴으로 칸을 비우고 채운다
 sb $zero,0($s3)
 jal {f['typ']}
 move $a0,$s1
 jal {f['idx']}
 nop
 andi $v0,$v0,0xffff
 sb $v0,1($s3)
 move $t1,$s6
 move $t2,$s7
 jal {L('set')}
 move $t3,$zero
 b {L('keep')}
 nop
{L('new')}:
 jal {L('chk')}
 nop
 beqz $v0,{L('n1')}
 nop
 jal {f['adv']}
 nop
 andi $v0,$v0,0xffff
 bnez $v0,{L('no')}
 nop
{L('n1')}:
 sb $zero,0($s3)
 jal {f['typ']}
 move $a0,$s1
 jal {f['idx']}
 nop
 andi $v0,$v0,0xffff
 sb $v0,1($s3)
 sltiu $t0,$s7,19
 bnez $t0,{L('n2')}
 ori $t2,$zero,0xff
 addiu $t2,$s7,-19
 ori $s7,$zero,0xff
{L('n2')}:
 move $t1,$s7
 jal {L('set')}
 move $t3,$zero
{L('keep')}:
 ori $t0,$zero,1
 sb $t0,0($s3)
 lh $t0,0x12($s4)
 sh $t0,2($s3)
 b {L('yes')}
 nop
 # 조합 중인지 v0
{L('chk')}:
 lbu $v0,0($s3)
 beqz $v0,{L('k9')}
 lh $t0,2($s3)
 lh $t1,0x12($s4)
 bne $t0,$t1,{L('k9')}
 move $v0,$zero
 lbu $t0,1($s3)
 sll $t0,$t0,1
 addu $t0,$t0,$s5
 lhu $t0,0($t0)
 lhu $t1,4($s3)
 xor $t0,$t0,$t1
 sltiu $v0,$t0,1
{L('k9')}:
 jr $ra
 nop
 # t1,t2,t3 로 글자를 정해 칸에 쓴다. 없으면 v0=0
{L('set')}:
 sw $ra,0x14($sp)
 sb $t1,14($s3)
 sb $t2,15($s3)
 jal zlook
 sb $t3,16($s3)
 beqz $v0,{L('s9')}
 lbu $t0,1($s3)
 sll $t0,$t0,1
 addu $t0,$t0,$s5
 sh $v0,0($t0)
 sh $v0,4($s3)
 lbu $t0,14($s3)
 sb $t0,8($s3)
 lbu $t0,15($s3)
 sb $t0,9($s3)
 lbu $t0,16($s3)
 sb $t0,10($s3)
{L('s9')}:
 lw $ra,0x14($sp)
 jr $ra
 nop
{L('del')}:
{pro}
 jal {L('chk')}
 nop
 beqz $v0,{L('d9')}
 lbu $t1,8($s3)
 lbu $t2,9($s3)
 lbu $t3,10($s3)
 ori $t9,$zero,0xff
 beqz $t3,{L('d1')}
 lui $t4,{hi(V['JSP'])}
 sll $t6,$t3,1
 addu $t6,$t6,$t4
 b {L('d5')}
 lbu $t3,{lo(V['JSP'])}($t6)
{L('d1')}:
 beq $t2,$t9,{L('d9')}
 nop
 beq $t1,$t9,{L('d9')}
 lui $t4,{hi(V['VC'])}
 addiu $t4,$t4,{lo(V['VC'])}
{L('d2')}:
 lbu $t5,0($t4)
 beq $t5,$t9,{L('d3')}
 lbu $t6,2($t4)
 beq $t6,$t2,{L('d4')}
 nop
 b {L('d2')}
 addiu $t4,$t4,3
{L('d4')}:
 b {L('d5')}
 move $t2,$t5
{L('d3')}:
 move $t2,$t9
{L('d5')}:
 jal {L('set')}
 nop
 beqz $v0,{L('d9')}
 nop
 b {L('d10')}
 nop
{L('d9')}:
 jal {f['dele']}
 sb $zero,0($s3)
{L('d10')}:
{epi}
 jr $ra
 addiu $sp,$sp,0x30
{L('pg')}:
{ldst('$a0')} lhu $v1,{base}($a0)
 beqz $v1,{L('pg1')}
 nop
 j {f['pg']}
 nop
{L('pg1')}:
 jr $ra
 sh $zero,{base+0xa}($a0)
'''
    return s,L,f
def zlook(V):
    return f'''
zlook:
 ori $t9,$zero,0xff
 beq $t2,$t9,zl1
 nop
 beq $t1,$t9,zl2
 sll $t4,$t1,2
 addu $t4,$t4,$t1
 sll $t4,$t4,2
 addu $t4,$t4,$t1
 addu $t4,$t4,$t2
 sll $t5,$t4,3
 subu $t4,$t5,$t4
 sll $t4,$t4,2
 addu $t4,$t4,$t3
 lui $t5,{hi(V['PR'])}
 addiu $t5,$t5,{lo(V['PR'])}
 move $t6,$zero
zl3:
 lhu $t7,0($t5)
 beq $t7,$t4,zl4
 addiu $t6,$t6,1
 sltiu $t7,$t6,160
 bnez $t7,zl3
 addiu $t5,$t5,2
 lui $t5,{hi(V['BM'])}
 addiu $t5,$t5,{lo(V['BM'])}
 srl $t6,$t4,3
 addu $t6,$t6,$t5
 lbu $t7,0($t6)
 andi $t8,$t4,7
 ori $t9,$zero,0x80
 srlv $t9,$t9,$t8
 and $t8,$t7,$t9
 beqz $t8,zl9
 move $v0,$zero
 # 앞선 비트 수
 addiu $t8,$t9,-1
 nor $t8,$t8,$zero
 xor $t8,$t8,$t9
 and $t7,$t7,$t8
zl5:
 beqz $t7,zl6
 nop
 addiu $t8,$t7,-1
 and $t7,$t7,$t8
 b zl5
 addiu $v0,$v0,1
zl6:
 beq $t5,$t6,zl7
 addiu $t6,$t6,-1
 b zl5
 lbu $t7,0($t6)
zl7:
 addiu $v0,$v0,{V['S0']}
 lui $t5,{hi(V['SK'])}
 addiu $t5,$t5,{lo(V['SK'])}
zl8:
 lhu $t6,0($t5)
 beqz $t6,zl9
 sltu $t7,$v0,$t6
 bnez $t7,zl9
 addiu $t5,$t5,2
 b zl8
 addiu $v0,$v0,1
zl4:
 jr $ra
 addiu $v0,$t6,{0x81-1}
zl1:
 jr $ra
 addiu $v0,$t1,{V['J0']}
zl2:
 jr $ra
 addiu $v0,$t2,{V['J0']+19}
zl9:
 jr $ra
 nop
'''
def build(ROM,M,J0,pri,rest,skips,H,used):
    """pri=0x81부터의 음절 160개, rest=정렬된 나머지(코드가 S0부터 skips를 건너뛰며 이어짐), used=한글이 차지한 코드 집합"""
    out=bytearray(0x20); V={'G':ZB,'J0':J0}
    def add(n,b,al=4):
        while len(out)%al: out.append(0)
        V[n]=ZB+len(out); out.extend(b)
    h=lambda L:struct.pack('>%dH'%len(L),*L)
    syl=lambda c:ord(c)-0xac00
    add('C2J',bytes(JONG.index(c) if c in JONG else 0 for c in CHO))
    add('JSP',bytes(sum(([0,0] if not c else [JONG.index(SPL[c][0]),CHO.index(SPL[c][1])] if c in SPL else [0,CHO.index(c)] for c in JONG),[])))
    add('VC',bytes(sum(([JUNG.index(x) for x in t] for t in VC),[])+[255,255,255]))
    add('PR',h([syl(c) for c in pri]+[0xffff]*(160-len(pri))))
    bm=bytearray(1400)
    for c in rest: s=syl(c); bm[s>>3]|=0x80>>(s&7)
    add('BM',bm); V['S0']=M[rest[0]]
    # 검산
    c=V['S0']
    for x in rest:
        while c in skips: c+=1
        assert M[x]==c,(x,c,M[x]); c+=1
    add('SK',h([k for k in sorted(skips) if k>=V['S0']]+[0]))
    P=[]
    def st(L): add('_',h(L+[0xffff]),2); return V['_']
    def ptr(L): add('_',struct.pack('>%dI'%len(L),*L)); return V['_']
    jr=[st([0 if c==' ' else J0+JAMO.index(c) for c in r.ljust(10)]) for r in ROWS]
    blank=st([0]*12)
    def sym(a,n=5):   # 원래 기호표(롬 주소) 옮기기
        R=[]
        for i in range(n):
            p=struct.unpack_from('>I',ROM,a+4*i)[0]-ZB+0x2fad0; L=[]
            while True:
                c=struct.unpack_from('>H',ROM,p)[0]; p+=2
                if c==0xffff: break
                L.append(0 if c in used else c)
            R.append(st(L))
        return R
    A=lambda s:[0x13b+0 if 0 else FULLA[c] for c in s]
    # 전각 영문·숫자 코드는 원래 기호표에서 읽는다
    def row(a): 
        p=struct.unpack_from('>I',ROM,a)[0]-ZB+0x2fad0; L=[]
        while struct.unpack_from('>H',ROM,p)[0]!=0xffff: L.append(struct.unpack_from('>H',ROM,p)[0]); p+=2
        return [x for x in L if x]
    Y=0x800cadc8-ZB+0x2fad0
    az=row(Y)+row(Y+4)+row(Y+8); num=row(Y+12); assert len(az)==26 and len(num)==10
    hr=lambda s:st([H[c] if c!=' ' else 0x800 for c in s.ljust(17)])
    e0=[st(az[0:10]),st(az[10:20]),st(az[20:26]),st(num),blank]
    e1=[st(num[:7]),st(num[7:]),blank,blank,blank]
    e2=[hr('abcdefghijklmnopq'),hr('rstuvwxyz'),hr('ABCDEFGHIJKLMNOPQ'),hr('RSTUVWXYZ'),hr('0123456789')]
    T0=ptr(jr*3); T1=ptr(e0+e1+e2)
    T2=ptr(sym(Y,20))
    # 음절: 첫소리 고르기 -> 목록
    base='ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ'; tens={'ㄱ':'ㄲ','ㄷ':'ㄸ','ㅂ':'ㅃ','ㅅ':'ㅆ','ㅈ':'ㅉ'}
    lr=[[J0+JAMO.index(c) for c in base[i*5:i*5+5]] for i in range(3)]
    T3=ptr([st(r+[0]*(10-len(r))) for r in lr]+[blank]*2)
    allk=sorted(pri+rest); grp=[0]*50
    for i,b in enumerate(base):
        S=[c for c in allk if CHO[syl(c)//588] in (b,tens.get(b))]; R=[]
        for k in range(0,len(S),11): R.append(st([J0+JAMO.index(b) if k==0 else 0]+[M[c] for c in S[k:k+11]]))
        while len(R)%5: R.append(blank)
        grp[i//5+5*(i%5)]=ptr(R+[0])
    T4=ptr(grp)
    while len(out)&7: out.append(0)
    src=''; ent={}
    sD,LD,fD=code('D',V); sA,LA,fA=code('A',V)
    src=sD+sA+zlook(V)
    at=ZB+len(out)
    # 이름표 주소를 얻으려 머리에 뛰기표를 둔다
    head=''.join(' j %s\n nop\n'%n for n in('D_key','D_del','D_pg','A_key','A_del','A_pg'))
    import re
    b=asm(head+re.sub(r'\bjal (?=[A-Za-z])','bal ',src),at); out.extend(b)
    ent={n:at+8*i for i,n in enumerate(('D_key','D_del','D_pg','A_key','A_del','A_pg'))}
    print('입력판 %x / %x (코드 %x)'%(len(out),ZL,len(b))); assert len(out)<=ZL
    return bytes(out),ent,(T0,T1,T2,T3,T4)
