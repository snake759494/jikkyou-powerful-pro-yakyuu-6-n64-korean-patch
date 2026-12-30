"""오프닝의 입체 로고(パワプロ6) 아래에 작은 한글 자막 판을 덧그린다. 로고 표시목록(0x801f82c0)을 부르는 값을 우리 목록으로 바꾼다"""
import struct
import numpy as np
from PIL import Image,ImageDraw,ImageFont
OLD=0x801f82c0; HI=0x801eef58  # lui $v0,0x8020 / addiu $v0,-0x7d40
def make(va,text='파워프로 6'):
    assert va&7==0
    F=ImageFont.truetype('fonts/Galmuri11-Bold.ttf',12); m=Image.new('1',(64,14)); d=ImageDraw.Draw(m); d.fontmode='1'
    W=[int(F.getlength(c)) if c!=' ' else 4 for c in text]; x=(64-sum(W)-len(text)+1)//2+1
    for c,w in zip(text,W): d.text((x,1),c,font=F,fill=1); x+=w+1
    a=np.array(m).astype(np.uint8)*15
    t=((a[:,0::2]<<4)|a[:,1::2]).astype(np.uint8).tobytes(); H=14; n16=len(t)//2
    X=384; Y0=-345; Y1=Y0-round(H*3693.42/2.64/118.5)
    v=b''
    for x,y,s,tt,c in((-X,Y0,0,0,(255,255,120)),(X,Y0,64,0,(255,255,120)),(X,Y1,64,H,(240,180,0)),(-X,Y1,0,H,(240,180,0))):
        v+=struct.pack('>3hH2h4B',x,y,0,0,s*64,tt*64,*c,255)
    def cc():
        w0=0xfc000000|15<<20|31<<15|7<<12|7<<9|15<<5|31
        w1=15<<28|15<<24|7<<21|7<<18|4<<15|7<<12|1<<9|4<<6|7<<3|1
        return w0,w1
    N=20; vt=va+8*N; tx=vt+64; dxt=(2048+3)//4
    D=[(0xde000000,OLD),(0xe7000000,0),(0xd9000000,0x00200004),(0xe200001c,0x00504240),(0xe3001201,0),cc(),
       (0xd7000002,0x80008000),(0xfd900000,tx),(0xf5900000,0x07080200),(0xe6000000,0),(0xf3000000,0x07000000|(n16-1)<<12|dxt),(0xe7000000,0),
       (0xf5800800,0x00080200),(0xf2000000,63<<14|(H-1)<<2),(0x01004008,vt),(0x06000204,0x00000406),(0xe7000000,0),(0xe3001201,0x2000),(0xdf000000,0),(0,0)]
    return b''.join(struct.pack('>II',a&0xffffffff,b&0xffffffff) for a,b in D)+v+t
def patch(rom,va):
    from seg import SEG
    a,b,_=SEG['J']; o=HI-b+a; assert struct.unpack_from('>II',rom,o)==(0x3c028020,0x244282c0)
    struct.pack_into('>H',rom,o+2,(va+0x8000)>>16); struct.pack_into('>H',rom,o+6,va&0xffff)
