"""MT19937-64 (Matsumoto & Nishimura 2004), the generator behind runiform(); vectorised with NumPy."""
import numpy as np

_N, _M = 312, 156
_U = np.uint64
_UM, _LM = _U(0xFFFFFFFF80000000), _U(0x7FFFFFFF)
_A = _U(0xB5026F5AA96619E9)


class MT64:
    def __init__(self, seed):
        self.seed(seed)

    def seed(self, seed):
        mask = (1 << 64) - 1
        s = [int(seed) & mask]
        for i in range(1, _N):
            s.append((6364136223846793005 * (s[-1] ^ (s[-1] >> 62)) + i) & mask)
        self.s = np.array(s, dtype=np.uint64)
        self.buf = np.zeros(0)

    def _twist(self):
        s = self.s
        old0 = s[:1].copy()

        def step(a, b, c):
            x = (a & _UM) | (b & _LM)
            return c ^ (x >> _U(1)) ^ np.where((x & _U(1)).astype(bool), _A, _U(0))
        new = np.empty_like(s)
        new[:_N - _M] = step(s[:_N - _M], s[1:_N - _M + 1], s[_M:])
        nxt = np.concatenate([s[_N - _M + 1:], new[:1]])
        new[_N - _M:] = step(s[_N - _M:], nxt, new[:_M])
        del old0
        self.s = new
        x = new.copy()
        x ^= (x >> _U(29)) & _U(0x5555555555555555)
        x ^= (x << _U(17)) & _U(0x71D67FFFEDA60000)
        x ^= (x << _U(37)) & _U(0xFFF7EEE000000000)
        x ^= x >> _U(43)
        return (x >> _U(11)).astype(float) / 9007199254740992.0

    def random(self, size=None):
        n = 1 if size is None else int(size)
        parts, have = [self.buf], len(self.buf)
        while have < n:
            z = self._twist()
            parts.append(z)
            have += _N
        z = np.concatenate(parts)
        self.buf = z[n:]
        out = z[:n]
        return float(out[0]) if size is None else out
