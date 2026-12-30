"""대사 출력 라이브러리(상주 자리 0x80039600~, 부팅 때 한 번 실음)"""
import keystone
BASE=0x80039600; LIM=0x8003b000  # 스케줄러 스레드 스택(0x80039580~0x8003b580)의 안 쓰는 아래쪽: 언제나 남아 있음
ks=keystone.Ks(keystone.KS_ARCH_MIPS,keystone.KS_MODE_MIPS32|keystone.KS_MODE_BIG_ENDIAN)
def asm(src,at):
    import re
    src=re.sub(r'#.*','',src); src=re.sub(r'\bjal (?=[A-Za-z_])','bal ',src)  # keystone은 jal 라벨을 gp 간접 호출로 바꿔 버린다
    L=['.set noreorder','.set noat']
    b,_=ks.asm('\n'.join(L)+'\n'+src,at); b=bytes(b)
    import capstone
    for i in capstone.Cs(capstone.CS_ARCH_MIPS,capstone.CS_MODE_MIPS32|capstone.CS_MODE_BIG_ENDIAN).disasm(b,at): assert '$gp' not in i.op_str,(hex(i.address),i.mnemonic,i.op_str)
    return b
def hi(a): return (a+0x8000)>>16&0xffff
def lo(a): x=a&0xffff; return x-65536 if x&0x8000 else x
def body(k,V):
    """k='D'(석세스) 또는 'E'(페넌트)"""
    D=k=='D'; o=dict(P=0xa0,X=0xa6,Y=0xa8,C=0xa4) if D else dict(P=0x3c4,X=0x3ca,Y=0x3cc,C=0x3c8)
    G=V['G']  # 상태: +0 LAST(h) +2 PEND(h) +4 SP(b) +5 START(b) +8 저장
    L=lambda n:'%s_%s'%(k,n)
    adv_bl=lambda x,y,wrap:f'''
 addiu $t0,$t0,0
'''
    s=f'''
{L('main')}:
 addiu $sp,$sp,-0x40
 sw $ra,0x3c($sp)
 sw $s3,0x38($sp)
 sw $s4,0x34($sp)
 sw $s5,0x30($sp)
 sw $s6,0x2c($sp)
 sw $s7,0x28($sp)
 sw $s0,0x24($sp)
 sw $s1,0x20($sp)
 sw $s2,0x1c($sp)
 lui $s4,{hi(G)}
 addiu $s4,$s4,{lo(G)}
'''
    if D: s+=f'''
 move $s5,$a0
 lui $s0,0x8023
 lw $s0,0x2358($s0)
 sll $s1,$s1,1
'''
    else: s+=f'''
 move $s2,$s0
 move $s0,$a0
 lw $s5,0x3d8($s0)
 lh $s1,0x3dc($s0)
 sll $s1,$s1,1
'''
    s+=f'''
{L('fetch')}:
 andi $s3,$s2,0x7f
 bnez $s3,{L('get')}
 lhu $v0,2($s4)
 beqz $v0,{L('get')}
 nop
 b {L('have')}
 sh $zero,2($s4)
{L('get')}:
 jal {L('getc')}
 nop
{L('have')}:
 ori $v1,$zero,0xffff
 beq $v0,$v1,{L('end')}
 ori $v1,$zero,0x4000
 beq $v0,$v1,{L('nl')}
 andi $s6,$v0,0xfff
 bnez $s3,{L('noadv')}
 addiu $t0,$s6,-0x13b
 sltiu $t0,$t0,10
 beqz $t0,{L('c1')}
 addiu $t0,$s6,-0x901
 addiu $s6,$s6,0x780
{L('c1')}:
 sltiu $t0,$t0,7
 beqz $t0,{L('c2')}
 addiu $t0,$s6,-0x908
 jal josa
 move $a0,$s6
 beqz $v0,{L('fetch')}
 move $s6,$v0
 b {L('c3')}
 nop
{L('c2')}:
 sltiu $t0,$t0,4
 beqz $t0,{L('c3')}
 sll $t0,$s6,1
 lui $v0,{hi(V['PT']-0x908*2)}
 addu $v0,$v0,$t0
 lhu $s6,{lo(V['PT']-0x908*2)}($v0)
 ori $t0,$zero,0x800
 sh $t0,2($s4)
{L('c3')}:
 ori $t0,$zero,{V['SP']}
 bne $s6,$t0,{L('c4')}
 lbu $t0,5($s4)
 ori $s6,$zero,0x800
{L('c4')}:
 beqz $t0,{L('c5')}
 sb $zero,5($s4)
 # 새 조각의 첫 글자: 문장부호 뒤면 한 칸
 lhu $t1,0($s4)
 lh $t2,{o['X']}($s0)
 beqz $t2,{L('c5')}
 andi $t2,$s6,0x7ff
 beqz $t2,{L('c5')}
 andi $t2,$s6,0x800
 bnez $t2,{L('c5')}
 ori $t3,$zero,{V['.']}
 beq $t1,$t3,{L('as')}
 ori $t3,$zero,{V['!']}
 beq $t1,$t3,{L('as')}
 ori $t3,$zero,{V['?']}
 bne $t1,$t3,{L('c5')}
 nop
{L('as')}:
 sh $s6,2($s4)
 ori $s6,$zero,0x800
{L('c5')}:
 andi $t0,$s6,0x7ff
 bnez $t0,{L('ink')}
 lh $t1,{o['X']}($s0)
'''
    if D: s+=f'''
 lh $t0,0x12($s0)
 ori $t2,$zero,0xb
 bne $t0,$t2,{L('c6')}
 nop
 lh $t1,0xb0($s0)
{L('c6')}:
'''
    s+=f'''
 ori $t0,$zero,1
 sb $t0,4($s4)
 sh $zero,0($s4)
 andi $t0,$s6,0x800
 beqz $t0,{L('bl')}
 ori $s7,$zero,2
 beqz $t1,{L('fetch')}
 ori $s7,$zero,1
{L('bl')}:
 b {L('put')}
 nop
{L('ink')}:
 andi $t0,$s6,0x800
 ori $s7,$zero,2
 beqz $t0,{L('i1')}
 lbu $t0,4($s4)
 ori $s7,$zero,1
{L('i1')}:
 beqz $t0,{L('put0')}
 sb $zero,4($s4)
 jal {L('meas')}
 nop
 slt $t0,$s1,$v0
 bnez $t0,{L('put0')}
 nop
 b {L('put1')}
 move $s7,$v0
{L('put0')}:
{L('put1')}:
 # 닫는 괄호류가 아니면 마지막 글자로 기억
 lui $t0,{hi(V['CL'])}
 addiu $t0,$t0,{lo(V['CL'])}
{L('cl')}:
 lhu $t1,0($t0)
 beqz $t1,{L('cl2')}
 addiu $t0,$t0,2
 bne $t1,$s6,{L('cl')}
 nop
 b {L('put')}
 nop
{L('cl2')}:
 sh $s6,0($s4)
{L('put')}:
 ori $t9,$zero,2
 andi $t0,$s6,0x800
 beqz $t0,{L('w')}
 nop
 ori $t9,$zero,1
{L('w')}:
'''
    if D: s+=f'''
 lh $t0,0x12($s0)
 ori $t1,$zero,0xb
 beq $t0,$t1,{L('blog')}
 nop
'''
    s+=f'''
 lh $a1,{o['X']}($s0)
 addu $t0,$a1,$s7
 slt $t0,$s1,$t0
 beqz $t0,{L('m1')}
 lhu $a2,{o['Y']}($s0)
 beqz $a1,{L('m1')}
 nop
 move $a1,$zero
 addiu $a2,$a2,1
{L('m1')}:
 addu $t0,$a1,$t9
 sh $t0,{o['X']}($s0)
 sh $a2,{o['Y']}($s0)
 slt $t1,$t0,$s1
 bnez $t1,{L('m2')}
 nop
 sh $zero,{o['X']}($s0)
 addiu $t0,$a2,1
 sh $t0,{o['Y']}($s0)
{L('m2')}:
 jal {L('draw')}
 move $a0,$s5
'''
    if D: s+=f'''
{L('blog')}:
 lh $t0,0xae($s0)
 beqz $t0,{L('ok')}
 lh $a1,0xb0($s0)
 addu $t0,$a1,$s7
 slt $t0,$s1,$t0
 beqz $t0,{L('b1')}
 lh $a2,0xb2($s0)
 beqz $a1,{L('b1')}
 nop
 sh $zero,0xb0($s0)
 jal {L('binc')}
 move $a1,$zero
{L('b1')}:
 bnez $a1,{L('b2')}
 andi $t0,$s6,0xfff
 ori $t1,$zero,0x800
 beq $t0,$t1,{L('ok')}
 nop
 lui $a0,0x8023
 lw $a0,0x2350($a0)
 lui $a3,0x8022
 jal 0x8000b2b4
 addiu $a3,$a3,0x7b74
 lh $a2,0xb2($s0)
 lui $a0,0x8023
 lw $a0,0x2350($a0)
 addiu $a2,$a2,1
 lui $a3,0x8022
 move $a1,$zero
 jal 0x8000b2b4
 addiu $a3,$a3,0x7b74
 move $a1,$zero
{L('b2')}:
 lh $a2,0xb2($s0)
 lui $a0,0x8023
 lw $a0,0x2350($a0)
 ori $t9,$zero,2
 andi $t0,$s6,0x800
 beqz $t0,{L('b3')}
 nop
 ori $t9,$zero,1
{L('b3')}:
 addu $t0,$a1,$t9
 slt $t1,$t0,$s1
 bnez $t1,{L('b4')}
 sh $t0,0xb0($s0)
 sh $zero,0xb0($s0)
 sw $a2,0x18($sp)
 jal {L('binc')}
 nop
 lw $a2,0x18($sp)
{L('b4')}:
 jal {L('drawb')}
 nop
'''
    s+=f'''
 b {L('ok')}
 nop
{L('noadv')}:
'''
    if D: s+=f'''
 lh $t0,0x12($s0)
 ori $t1,$zero,0xb
 beq $t0,$t1,{L('ok')}
 nop
'''
    s+=f'''
 lh $a1,{o['X']}($s0)
 lh $a2,{o['Y']}($s0)
 jal {L('draw')}
 move $a0,$s5
 b {L('ok')}
 nop
{L('nl')}:
 ori $t0,$zero,1
 sb $t0,4($s4)
 sb $zero,5($s4)
 sh $zero,0($s4)
'''
    if D: s+=f'''
 lh $t0,0x12($s0)
 ori $t1,$zero,0xb
 beq $t0,$t1,{L('n1')}
 nop
'''
    s+=f'''
 lh $t0,{o['X']}($s0)
 beqz $t0,{L('n1')}
 lhu $t1,{o['Y']}($s0)
 sh $zero,{o['X']}($s0)
 addiu $t1,$t1,1
 sh $t1,{o['Y']}($s0)
{L('n1')}:
'''
    if D: s+=f'''
 lh $t0,0xae($s0)
 beqz $t0,{L('ok')}
 lh $t0,0xb0($s0)
 beqz $t0,{L('ok')}
 lh $a2,0xb2($s0)
 jal {L('binc')}
 sh $zero,0xb0($s0)
'''
    else: s+=f'''
 lh $t0,0x3d2($s0)
 beqz $t0,{L('ok')}
 lh $t0,0x3d4($s0)
 beqz $t0,{L('ok')}
 lhu $t1,0x3d6($s0)
 sh $zero,0x3d4($s0)
 addiu $t1,$t1,1
 sh $t1,0x3d6($s0)
'''
    s+=f'''
{L('ok')}:
'''
    if not D: s+=f'''
 lhu $t0,2($s4)
 bnez $t0,{L('ok2')}
 lw $v0,0x3c4($s0)
 lhu $t0,0($v0)
 ori $t1,$zero,0xffff
 beq $t0,$t1,{L('end')}
 nop
{L('ok2')}:
'''
    s+=f'''
 b {L('ret')}
 move $v0,$zero
{L('end')}:
 bnez $s3,{L('e1')}
 ori $t0,$zero,1
 sb $t0,5($s4)
 sb $t0,4($s4)
{L('e1')}:
'''
    s+=' sb $zero,0xa($s0)\n' if D else ' sb $zero,0x32e($s0)\n'
    s+=f'''
 lw $v0,{o['P']}($s0)
{L('ret')}:
 lw $ra,0x3c($sp)
 lw $s3,0x38($sp)
 lw $s4,0x34($sp)
 lw $s5,0x30($sp)
 lw $s6,0x2c($sp)
 lw $s7,0x28($sp)
 lw $s0,0x24($sp)
 lw $s1,0x20($sp)
 lw $s2,0x1c($sp)
 addiu $sp,$sp,0x40
 j {V['retD'] if D else V['retE']}
 nop
# 글자 읽기 -> v0 (읽은 만큼 나아감, 끝은 16비트일 때 그대로)
{L('getc')}:
'''
    if D: s+=f'''
 andi $t0,$s2,0x80
 beqz $t0,{L('g1')}
 nop
 j 0x80214ed0
 nop
{L('g1')}:
'''
    s+=f'''
 lw $t0,{o['P']}($s0)
 lhu $v0,0($t0)
 ori $t1,$zero,0xffff
 beq $v0,$t1,{L('g2')}
 addiu $t0,$t0,2
 sw $t0,{o['P']}($s0)
{L('g2')}:
 jr $ra
 nop
# 이번 글자(s6,너비 s7)부터 낱말 끝까지 반각 칸 수 -> v0
{L('meas')}:
 addiu $sp,$sp,-0x20
 sw $ra,0x1c($sp)
 lw $t0,{o['P']}($s0)
 sw $t0,0x18($sp)
'''
    if D: s+='''
 lui $t0,0x8023
 lbu $t0,0x2364($t0)
 sb $t0,0x14($sp)
'''
    s+=f'''
 sw $s7,0x10($sp)
 lhu $t0,2($s4)
 bnez $t0,{L('q2')}
 nop
{L('q1')}:
 jal {L('getc')}
 nop
 ori $t0,$zero,0xffff
 beq $v0,$t0,{L('q2')}
 ori $t0,$zero,0x4000
 beq $v0,$t0,{L('q2')}
 andi $t0,$v0,0x7ff
 beqz $t0,{L('q2')}
 andi $v0,$v0,0xfff
 ori $t0,$zero,{V['SP']}
 beq $v0,$t0,{L('q2')}
 lw $t1,0x10($sp)
 addiu $t0,$v0,-0x908
 sltiu $t0,$t0,4
 bnez $t0,{L('q3')}
 andi $t0,$v0,0x800
 beqz $t0,{L('q4')}
 addiu $t2,$v0,-0x901
 sltiu $t2,$t2,7
 bnez $t2,{L('q4')}
 nop
 b {L('q5')}
 addiu $t1,$t1,1
{L('q4')}:
 addiu $t1,$t1,2
{L('q5')}:
 slt $t0,$s1,$t1
 beqz $t0,{L('q1')}
 sw $t1,0x10($sp)
 b {L('q2')}
 nop
{L('q3')}:
 addiu $t1,$t1,1
 sw $t1,0x10($sp)
{L('q2')}:
 lw $t0,0x18($sp)
 sw $t0,{o['P']}($s0)
'''
    if D: s+='''
 lbu $t0,0x14($sp)
 lui $at,0x8023
 sb $t0,0x2364($at)
'''
    s+=f'''
 lw $v0,0x10($sp)
 lw $ra,0x1c($sp)
 jr $ra
 addiu $sp,$sp,0x20
# 그리기 a0 위젯 a1 반각열 a2 행 s6 글자
{L('draw')}:
'''
    if D: s+=f'''
 lh $t0,0x12($s0)
 ori $t1,$zero,6
 bne $t0,$t1,{L('drawb')}
 nop
 addiu $a1,$a1,6
'''
    s+=f'''
{L('drawb')}:
 lh $t0,0x44($a0)
 lh $t1,0x46($a0)
 sll $t0,$t0,1
 mult $t0,$t1
 mflo $t1
 sll $a2,$a2,16
 sra $a2,$a2,16
 mult $t0,$a2
 mflo $t2
 beqz $t1,{L('d9')}
 addu $t2,$t2,$a1
 divu $zero,$t2,$t1
 mfhi $t2
 lw $t3,0x58($a0)
 sll $t2,$t2,1
 addu $t3,$t3,$t2
 lhu $t4,{o['C']}($s0)
 sll $t4,$t4,12
 or $t4,$t4,$s6
 sh $t4,0($t3)
 andi $t5,$s6,0x800
 bnez $t5,{L('d9')}
 ori $t5,$zero,0x800
 sll $t1,$t1,1
 addiu $t2,$t2,2
 beq $t2,$t1,{L('d9')}
 nop
 sh $t5,2($t3)
{L('d9')}:
 jr $ra
 nop
'''
    if D: s+=f'''
{L('binc')}:
 addiu $a2,$a2,1
 slti $t0,$a2,0x401
 bnez $t0,{L('bi')}
 nop
 addiu $a2,$a2,-0x100
{L('bi')}:
 jr $ra
 sh $a2,0xb2($s0)
'''
    return s
def common(V):
    G=V['G']
    return f'''
# 조사: a0 = 0x901~0x907 -> v0 글자코드(0=없음)
josa:
 lhu $t0,0($s4)
 andi $t1,$t0,0x7ff
 beqz $t1,j2
 ori $t2,$zero,0
 # 받침표: 2비트씩, 전각은 0~0x6bf, 반각은 +0x6c0
 andi $t3,$t0,0x800
 beqz $t3,j1
 nop
 addiu $t1,$t1,0x6c0
j1:
 srl $t3,$t1,2
 lui $t4,{hi(V['FT'])}
 addu $t4,$t4,$t3
 lbu $t4,{lo(V['FT'])}($t4)
 andi $t1,$t1,3
 sll $t1,$t1,1
 srlv $t4,$t4,$t1
 andi $t2,$t4,3
j2:
 # t2: 0 받침없음 1 ㄹ 2 받침
 addiu $t0,$a0,-0x901
 ori $t1,$zero,4
 bne $t0,$t1,j3
 nop
 # 으로/로
 ori $t1,$zero,2
 bne $t2,$t1,j3
 ori $t2,$zero,0
 ori $t2,$zero,{V['로']}
 sh $t2,2($s4)
 jr $ra
 ori $v0,$zero,{V['으']}
j3:
 sltu $t2,$zero,$t2
 sll $t0,$t0,2
 sll $t2,$t2,1
 addu $t0,$t0,$t2
 lui $v0,{hi(V['JT'])}
 addu $v0,$v0,$t0
 jr $ra
 lhu $v0,{lo(V['JT'])}($v0)
'''
def strw(rom=0,ln=0):
    """boot 0x8000b2b4~0x8000b403 제자리(경기 중에는 글꼴 자리 라이브러리가 사라지므로)"""
    a='''
 ori $t8,$zero,0
strw:
 lh $t0,0x44($a0)
 lh $t1,0x46($a0)
 sll $a1,$a1,16
 sra $a1,$a1,15
 sll $a2,$a2,16
 sra $a2,$a2,16
 sll $t0,$t0,1
 mult $t0,$t1
 mflo $t1
 mult $t0,$a2
 mflo $a2
 lw $t9,0x58($a0)
 beqz $t1,s9
 addu $a2,$a2,$a1
s1:
 lhu $v0,0($a3)
 ori $v1,$zero,0xffff
 beq $v0,$v1,s9
 addiu $a3,$a3,2
 ori $v1,$zero,0x90d
 beq $v0,$v1,s4
 ori $v1,$zero,0x90c
 bne $v0,$v1,s5
 # newline
 addiu $t2,$a2,-1
 divu $zero,$t2,$t0
 mflo $t2
 addiu $t2,$t2,1
 mult $t2,$t0
 mflo $a2
 b s1
 addu $a2,$a2,$a1
s4:
 lhu $t2,0($a3)
 lhu $t3,2($a3)
 sll $t2,$t2,16
 b s1
 or $a3,$t2,$t3
'''
    b='''
 lw $t0,0x10($sp)
 sll $t8,$a3,12
 b strw
 move $a3,$t0
s5:
 andi $t6,$v0,0x800
 divu $zero,$a2,$t1
 mfhi $t2
 beqz $t8,s8
 addiu $a2,$a2,1
 andi $v0,$v0,0xfff
 or $v0,$v0,$t8
s8:
 sll $t2,$t2,1
 addu $t2,$t2,$t9
 bnez $t6,s1
 sh $v0,0($t2)
 addiu $a2,$a2,1
 ori $t3,$zero,0x800
 b s1
 sh $t3,2($t2)
s9:
 jr $ra
 nop
'''
    import re
    n=len([l for l in re.sub('#.*','',a).split('\n') if l.strip() and ':' not in l]); assert n<=40,n
    b+=f'''
 # 부팅 때 main 세그먼트를 읽은 뒤 라이브러리도 읽는다
 addiu $sp,$sp,-0x18
 sw $ra,0x14($sp)
 jal 0x800018c4
 nop
 lui $a0,{hi(rom)}
 addiu $a0,$a0,{lo(rom)}
 lui $a1,{hi(BASE)}
 addiu $a1,$a1,{lo(BASE)}
 jal 0x800018c4
 ori $a2,$zero,{ln}
 lw $ra,0x14($sp)
 jr $ra
 addiu $sp,$sp,0x18
'''
    r=asm(a+' nop\n'*(40-n)+b,0x8000b2b4); assert r[0xa0:0xa4]==bytes.fromhex('8fa80010'),r[0xa0:0xa4].hex(); assert len(r)<=0x150,hex(len(r)); return r,0x8000b2b4+len(r)-13*4
def walk():
    """main 0x8012c728: 캠프 해설 문자열의 글자를 경기용 글꼴 캐시에 모으기(0x90d 주소 이어 읽기를 따라감)"""
    r=asm('''
 addiu $sp,$sp,-0x20
 sw $ra,0x1c($sp)
 sw $s0,0x10($sp)
 sw $s1,0x14($sp)
 sw $s2,0x18($sp)
 lui $s0,0x8016
 addiu $s0,$s0,0x21e4
w1:
 lw $s1,0($s0)
 lui $t0,0x8016
 addiu $t0,$t0,0x21e0
 beq $s1,$t0,w9
 addiu $s0,$s0,4
w2:
 lhu $s2,0($s1)
 ori $t0,$zero,0xffff
 beq $s2,$t0,w1
 addiu $s1,$s1,2
 ori $t0,$zero,0x90d
 bne $s2,$t0,w3
 andi $t0,$s2,0x800
 lhu $t1,0($s1)
 lhu $t2,2($s1)
 sll $t1,$t1,16
 b w2
 or $s1,$t1,$t2
w3:
 bnez $t0,w2
 sltiu $t0,$s2,0x181
 bnez $t0,w2
 nop
 jal 0x8012c6cc
 move $a0,$s2
 andi $v0,$v0,0xff
 bnez $v0,w2
 nop
 lui $a1,0x8018
 lhu $a1,-0x4b2c($a1)
 jal 0x8012c474
 move $a0,$s2
 lui $a1,0x8018
 lhu $a1,-0x4b2c($a1)
 jal 0x8012c404
 move $a0,$s2
 lui $t0,0x8018
 lhu $v0,-0x4b2c($t0)
 addiu $v0,$v0,1
 b w2
 sh $v0,-0x4b2c($t0)
w9:
 lw $ra,0x1c($sp)
 lw $s0,0x10($sp)
 lw $s1,0x14($sp)
 lw $s2,0x18($sp)
 jr $ra
 addiu $sp,$sp,0x20
''',0x8012c728); assert len(r)<=0x104; return r
def build(M,H,final):
    """final(code)->0/1/2"""
    import struct
    p=BASE; V={}
    V['G']=p; p+=16
    h=lambda L:b''.join(struct.pack('>H',x) for x in L)
    out=bytearray(16); out[4]=1
    def add(n,b):
        nonlocal p
        while len(out)&3: out.append(0)
        V[n]=BASE+len(out); out.extend(b)
    add('PT',h([H['.'],H[','],H['!'],H['?']]))
    add('CL',h([H[c] for c in ')"\'」']+[0]))
    add('JT',h([M['는'],M['은'],M['가'],M['이'],M['를'],M['을'],M['와'],M['과'],M['로'],M['로'],M['야'],M['아'],0,M['이']]))
    ft=bytearray((0x6c0+0x100+3)//4)
    for i in range(0x6c0+0x100):
        ft[i>>2]|=final(i if i<0x6c0 else 0x800|(i-0x6c0))<<(2*(i&3))
    add('FT',ft)
    while len(out)&15: out.append(0)
    V.update({'SP':0x8fe,'.':H['.'],'!':H['!'],'?':H['?'],'로':M['로'],'으':M['으'],'retD':0x802153cc,'retE':0x801f8ee4})
    ent={}
    for k in 'DE':
        while len(out)&7: out.append(0)
        ent[k]=BASE+len(out); out.extend(asm(body(k,V)+common(V).replace('josa','josa').replace('j1','%sj1'%k).replace('j2','%sj2'%k).replace('j3','%sj3'%k),BASE+len(out)))
    return bytes(out),ent,V
if __name__=='__main__':
    import sys; sys.path.insert(0,'tools')
    from ko import *
    M,*_=build_map(); M.setdefault('으',0x81)
    b,e,V=build(M,H,lambda c:0); print(len(b),{k:hex(v) for k,v in e.items()},hex(LIM-BASE))
