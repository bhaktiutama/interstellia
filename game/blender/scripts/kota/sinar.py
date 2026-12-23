"""Pelacak sinar cepat (sinar.c) untuk memanggang cahaya: Sinar(V, F).lacak(asal, arah, jauh) -> (nomor segitiga atau -1, jarak)."""
import ctypes
import os
import subprocess
import tempfile

import numpy as np

_so = os.path.join(tempfile.gettempdir(), "interstellia_sinar_%d.so" % int(os.path.getmtime(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sinar.c"))))
if not os.path.exists(_so):
    _tmp = _so + ".%d" % os.getpid()
    subprocess.run(["gcc", "-O3", "-ffast-math", "-march=native", "-shared", "-fPIC", "-o", _tmp, os.path.join(os.path.dirname(os.path.abspath(__file__)), "sinar.c"), "-lm"], check=True)
    os.replace(_tmp, _so)
_L = ctypes.CDLL(_so)
_L.bvh_buat.restype = ctypes.c_void_p
_f = lambda a: a.ctypes.data_as(ctypes.c_void_p)


class Sinar:
    def __init__(s, V, F):
        t = np.ascontiguousarray(np.asarray(V, np.float32)[np.asarray(F)].reshape(-1, 9))
        s.b = ctypes.c_void_p(_L.bvh_buat(_f(t), len(t)))

    def lacak(s, o, d, jauh=1e4, apa_saja=False):
        o, d = np.ascontiguousarray(o, np.float32), np.ascontiguousarray(d, np.float32)
        n = len(o)
        tm = np.ascontiguousarray(np.broadcast_to(np.asarray(jauh, np.float32), (n,)))
        hf, ht = np.zeros(n, np.int32), np.zeros(n, np.float32)
        _L.bvh_lacak(s.b, _f(o), _f(d), _f(tm), n, int(apa_saja), _f(hf), _f(ht))
        return hf, ht
