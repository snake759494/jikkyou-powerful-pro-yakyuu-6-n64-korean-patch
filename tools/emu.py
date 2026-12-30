"""헤드리스 N64 libretro 래퍼 (창 없이 백그라운드 실행)."""
import ctypes as C, sys, os
_x=os._exit
def _fx(n): sys.stdout.flush(); _x(n)
os._exit=_fx
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent
ROM_ORIG = HERE.parent / 'data' / 'orig.z64'
class Info(C.Structure):
    _fields_ = [('path', C.c_char_p), ('data', C.c_void_p), ('size', C.c_size_t), ('meta', C.c_char_p)]
class Var(C.Structure):
    _fields_ = [('key', C.c_char_p), ('value', C.c_char_p)]
ENV = C.CFUNCTYPE(C.c_bool, C.c_uint, C.c_void_p)
VIDEO = C.CFUNCTYPE(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)
AUDIO = C.CFUNCTYPE(None, C.c_int16, C.c_int16)
BATCH = C.CFUNCTYPE(C.c_size_t, C.c_void_p, C.c_size_t)
POLL = C.CFUNCTYPE(None)
INPUT = C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)
# libretro 패드 -> N64 : B=A, Y=B, start, dpad, L2=Z, L,R
BTN = {'a': 0, 'b': 1, 'start': 3, 'up': 4, 'down': 5, 'left': 6, 'right': 7, 'l': 10, 'r': 11, 'z': 12}
AX = {'su': (0, 1, -32767), 'sd': (0, 1, 32767), 'sl': (0, 0, -32767), 'sr': (0, 0, 32767),
      'cu': (1, 1, -32767), 'cd': (1, 1, 32767), 'cl': (1, 0, -32767), 'cr': (1, 0, 32767)}
FORCE = {
 'mupen64plus_next': {b'mupen64plus-rdp-plugin': b'angrylion', b'mupen64plus-rsp-plugin': b'cxd4',
   b'mupen64plus-angrylion-multithread': b'4', b'mupen64plus-angrylion-vioverlay': b'Unfiltered', b'mupen64plus-cpucore': b'dynamic_recompiler', b'mupen64plus-pak1': b'memory'},
 'parallel_n64': {b'parallel-n64-gfxplugin': b'angrylion', b'parallel-n64-rspplugin': b'cxd4', b'parallel-n64-cpucore': b'dynamic_recompiler',
   b'parallel-n64-angrylion-multithread': b'1', b'parallel-n64-angrylion-vioverlay': b'Unfiltered', b'parallel-n64-pak1': b'memory'}}
class Emu:
    def __init__(self, rom=ROM_ORIG, corename='parallel_n64', opts=None, verbose=False):
        self.core = core = C.CDLL(str(HERE / 'libretro' / (corename + '_libretro.dll')))
        self.vars = {}; self.force = dict(FORCE[corename]); self.force.update(opts or {})
        self.dirs = C.create_string_buffer(str(HERE.parent / 'out').encode('mbcs'))
        self.pixfmt = 0; self.last = None; self.pressed = set(); self.frame = 0; self.ports = {0}
        @ENV
        def env(cmd, data):
            c = cmd & 0xffff
            if c in (9, 30, 31): C.cast(data, C.POINTER(C.c_char_p))[0] = C.cast(self.dirs, C.c_char_p); return True
            if c == 10: self.pixfmt = C.cast(data, C.POINTER(C.c_int))[0]; return True
            if c == 15:
                v = C.cast(data, C.POINTER(Var)).contents
                x = self.force.get(v.key, self.vars.get(v.key))
                if verbose and v.key not in self.seen: self.seen.add(v.key); print(v.key, x)
                v.value = x; return bool(x)
            if c == 16:
                vv = C.cast(data, C.POINTER(Var)); i = 0
                while vv[i].key:
                    self.vars[vv[i].key] = vv[i].value.split(b'; ')[-1].split(b'|')[0]; i += 1
                return True
            if c in (17, 3): C.cast(data, C.POINTER(C.c_bool))[0] = c == 3; return True
            if c in (18, 37, 32, 11, 35): return True
            if verbose: print('env', c)
            return False
        self.seen = set()
        @VIDEO
        def video(data, w, h, pitch):
            if data and data != C.c_void_p(-1).value: self.last = (C.string_at(data, pitch * h), w, h, pitch, self.pixfmt)
        @INPUT
        def inp(port, device, index, ident):
            if port not in self.ports: return 0
            if device == 1: return int(any(BTN.get(k) == ident for k in self.pressed))
            if device == 5:
                for k in self.pressed:
                    a = AX.get(k)
                    if a and a[0] == index and a[1] == ident: return a[2]
            return 0
        self._cb = [env, video, AUDIO(lambda a, b: None), BATCH(lambda d, n: n), POLL(lambda: None), inp]
        for name, fn in zip(['environment', 'video_refresh', 'audio_sample', 'audio_sample_batch', 'input_poll', 'input_state'], self._cb):
            getattr(core, 'retro_set_' + name)(fn)
        core.retro_init()
        core.retro_load_game.argtypes = [C.POINTER(Info)]; core.retro_load_game.restype = C.c_bool
        data = Path(rom).read_bytes() if not isinstance(rom, (bytes, bytearray)) else bytes(rom)
        self._rombuf = C.create_string_buffer(data, len(data))
        self._info = Info(b'game.z64', C.cast(self._rombuf, C.c_void_p), len(data), None)
        assert core.retro_load_game(C.byref(self._info)), 'load'
        core.retro_get_memory_size.argtypes = [C.c_uint]; core.retro_get_memory_size.restype = C.c_size_t
        core.retro_get_memory_data.argtypes = [C.c_uint]; core.retro_get_memory_data.restype = C.c_void_p
        core.retro_serialize_size.restype = C.c_size_t
        core.retro_serialize.argtypes = [C.c_void_p, C.c_size_t]; core.retro_serialize.restype = C.c_bool
        core.retro_unserialize.argtypes = [C.c_void_p, C.c_size_t]; core.retro_unserialize.restype = C.c_bool
        core.retro_set_controller_port_device.argtypes = [C.c_uint, C.c_uint]
        for p in range(2): core.retro_set_controller_port_device(p, 1)
        if os.environ.get('PAK','1')=='1': self.format_pak()
    def format_pak(self):
        """컨트롤러 팩 1번을 빈 정식 형식으로"""
        import struct
        n=self.core.retro_get_memory_size(0); p=self.core.retro_get_memory_data(0)
        if n<0x8800: return
        m=bytearray(0x8000); m[:0x20]=bytes([0x81]+list(range(1,0x20)))
        i=bytearray(b'\xff'*4+bytes(range(20))+b'\0\1\1\0'); k=sum(struct.unpack('>14H',i))&0xffff; i+=struct.pack('>HH',k,(0xfff2-k)&0xffff)
        for o in (0x20,0x60,0x80,0xc0): m[o:o+32]=i
        t=bytearray(b'\0\0'*5+b'\0\3'*123); t[1]=sum(t[10:])&0xff; m[0x100:0x200]=t; m[0x200:0x300]=t
        C.memmove(p+0x800, bytes(m), len(m))
    @property
    def ram(self):
        n = self.core.retro_get_memory_size(2); p = self.core.retro_get_memory_data(2)
        return np.ctypeslib.as_array((C.c_uint32 * (n // 4)).from_address(p))
    def dump(self): return self.ram.byteswap().tobytes()
    def rd(self, a, n):
        a &= 0x7fffff; s = a & ~3; e = (a + n + 3) & ~3
        return self.ram[s // 4:e // 4].byteswap().tobytes()[a - s:a - s + n]
    def wr(self, a, b):
        a &= 0x7fffff; s = a & ~3; e = (a + len(b) + 3) & ~3
        t = bytearray(self.ram[s // 4:e // 4].byteswap().tobytes()); t[a - s:a - s + len(b)] = b
        self.ram[s // 4:e // 4] = np.frombuffer(bytes(t), '>u4')
    def run(self, n=1, keys=()):
        self.pressed = set(keys.split('+')) if isinstance(keys, str) else set(keys)
        for _ in range(n): self.core.retro_run(); self.frame += 1
        self.pressed = set()
    def press(self, key, hold=4, after=20): self.run(hold, key); self.run(after)
    def save(self):
        n = self.core.retro_serialize_size(); b = C.create_string_buffer(n)
        assert self.core.retro_serialize(b, n); return b.raw
    def load(self, data):
        b = C.create_string_buffer(data, len(data)); assert self.core.retro_unserialize(b, len(data))
    def image(self):
        raw, w, h, pitch, fmt = self.last; bpp = 4 if fmt == 1 else 2
        a = np.frombuffer(raw, np.uint32 if bpp == 4 else np.uint16).reshape(h, pitch // bpp)[:, :w].astype(np.uint32)
        if fmt == 1: r, g, b = (a >> 16) & 255, (a >> 8) & 255, a & 255
        else: r, g, b = ((a >> 11) & 31) * 255 // 31, ((a >> 5) & 63) * 255 // 63, (a & 31) * 255 // 31
        return Image.fromarray(np.dstack([r, g, b]).astype(np.uint8))
    def shot(self, path, scale=1):
        im = self.image()
        if scale != 1: im = im.resize((im.width * scale, im.height * scale), 0)
        im.save(path); return path
