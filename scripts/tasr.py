# ctypes wrapper for the TinyASR C API (include/tinyasr.h, include/tinylid.h)
import ctypes as C,json,numpy as np
from common import MODELS
M=MODELS/'tinyasr'
L=C.CDLL(str(M/'libtinyasr.so')); P=C.c_void_p; F=C.POINTER(C.c_float)
def sig(n,r,*a): f=getattr(L,n); f.restype=r; f.argtypes=a; return f
sig('tinyasr_load_file',P,C.c_char_p,C.c_char_p,C.c_char_p,C.c_size_t); sig('tinyasr_set_threads',None,P,C.c_uint32)
sig('tinyasr_lang_count',C.c_uint32,P); sig('tinyasr_lang',C.c_char_p,P,C.c_uint32); sig('tinyasr_free',None,P)
sig('tinyasr_file_new',P,P,C.c_char_p,C.c_uint32,C.c_char_p,C.c_size_t); sig('tinyasr_file_push',None,P,F,C.c_size_t)
sig('tinyasr_file_finish',None,P); sig('tinyasr_file_next',C.c_char_p,P); sig('tinyasr_file_free',None,P)
sig('tinylid_load',P,C.c_char_p,C.c_size_t); sig('tinylid_set_vad',C.c_int32,P,C.c_char_p,C.c_size_t); sig('tinylid_set_threads',None,P,C.c_uint32)
sig('tinylid_detect',C.c_int32,P,F,C.c_size_t,C.c_char_p,C.c_char_p,C.c_size_t,F)
class Lid:
    def __init__(s,th=4):
        b=(M/'tinylid.bin').read_bytes(); v=(M/'silero_vad.onnx').read_bytes(); s.p=L.tinylid_load(b,len(b)); assert s.p; L.tinylid_set_vad(s.p,v,len(v)); L.tinylid_set_threads(s.p,th)
    def __call__(s,a,c=''):
        o=C.create_string_buffer(32); p=C.c_float(); r=L.tinylid_detect(s.p,a.ctypes.data_as(F),len(a),c.encode(),o,32,C.byref(p)); return (o.value.decode() if r==1 else None),p.value
class Asr:
    def __init__(s,pack,th=4):
        e=C.create_string_buffer(512); s.p=L.tinyasr_load_file(str(M/(pack+'.tzf')).encode(),str(M/'silero_vad.onnx').encode(),e,512); assert s.p,e.value
        L.tinyasr_set_threads(s.p,th); s.langs=[L.tinyasr_lang(s.p,i).decode() for i in range(L.tinyasr_lang_count(s.p))]
    def __call__(s,a,lang,beam=0):
        e=C.create_string_buffer(512); f=L.tinyasr_file_new(s.p,lang.encode(),beam,e,512); assert f,e.value; w=[]
        L.tinyasr_file_push(f,a.ctypes.data_as(F),len(a)); L.tinyasr_file_finish(f)
        while (j:=L.tinyasr_file_next(f)) is not None: w+=json.loads(j)
        L.tinyasr_file_free(f); return ' '.join(x['text'] for x in w)
    def free(s): L.tinyasr_free(s.p)
PACKS=sorted(p.stem for p in M.glob('*.tzf'))
