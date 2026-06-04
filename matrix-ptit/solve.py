#!/usr/bin/env python3
# Solve blockChainPTIT "Let play with the matrix!"
# Pure Python, no Sage needed.

from math import gcd, isqrt
from decimal import Decimal, getcontext

p = 61996545789950044511807056126248141945304434838920379595334089328489467238193

# hints = [A*z2 + C, B*z2 + D]
A = 60063441005095171597098858010795632629468865189663817083811738261468640425838
B = 1933104784854872914708198115452509315835569649256562511522351067020826812355
C = 18190931364402322785572512418893267163264663934344191594397727140941016963494
D = 22576394155028824954295303146749596176130404633621215135608577696849350286187
P0 = "504431219805193233494638855346643150"
P1 = "437561477922777662981107858757923689"

# Sage's algebraic closure generator z2 for degree 2 is primitive; for this p,
# the primitive root of GF(p) is 5, so Norm(z2)=5.
NORM_Z = 5
TRACE_Z = ((D - C) * pow(A, -1, p)) % p   # because conjugate(z)=TRACE_Z-z

class Fp2:
    """Element a*z + b in GF(p^2), with z^2 - TRACE_Z*z + NORM_Z = 0."""
    __slots__ = ("a", "b")
    def __init__(self, a=0, b=0):
        self.a = a % p
        self.b = b % p
    def __add__(self, other):
        other = to_fp2(other)
        return Fp2(self.a + other.a, self.b + other.b)
    def __sub__(self, other):
        other = to_fp2(other)
        return Fp2(self.a - other.a, self.b - other.b)
    def __neg__(self):
        return Fp2(-self.a, -self.b)
    def __mul__(self, other):
        other = to_fp2(other)
        a, b, c, d = self.a, self.b, other.a, other.b
        return Fp2(a*c*TRACE_Z + a*d + b*c, b*d - a*c*NORM_Z)
    def __pow__(self, e):
        if e < 0:
            return self.inv() ** (-e)
        out = Fp2(0, 1)
        base = self
        while e:
            if e & 1:
                out = out * base
            base = base * base
            e >>= 1
        return out
    def __eq__(self, other):
        other = to_fp2(other)
        return self.a == other.a and self.b == other.b
    def conj(self):
        return Fp2(-self.a, self.b + self.a * TRACE_Z)
    def inv(self):
        # (a*z+b)^(-1) = conjugate / norm
        norm = (self.b*self.b + self.a*self.b*TRACE_Z + self.a*self.a*NORM_Z) % p
        return Fp2(-self.a * pow(norm, -1, p), (self.b + self.a*TRACE_Z) * pow(norm, -1, p))
    def is_base(self):
        return self.a == 0
    def base(self):
        assert self.is_base()
        return self.b

def to_fp2(x):
    return x if isinstance(x, Fp2) else Fp2(0, x)

def as16(x):
    return x.to_bytes(16, "big")

def printable16(x):
    return 0 <= x < 1 << 128 and all(32 <= c <= 126 for c in as16(x))

def possible_sum16(t):
    """Check if t can be a+d for two 16-byte printable big-endian integers."""
    if not (0 <= t < 1 << 129):
        return False
    tb = t.to_bytes(17, "big")
    carries = {0}
    for pos in range(16, 0, -1):
        target = tb[pos]
        nxt = set()
        for cin in carries:
            for cout in (0, 1):
                ssum = target + 256*cout - cin
                if 64 <= ssum <= 252:   # 0x20+0x20 ... 0x7e+0x7e
                    nxt.add(cout)
        carries = nxt
        if not carries:
            return False
    return tb[0] in carries

# 1) Recover candidate eigenvalues of M.
mu = Fp2(A, C)
mu_bar = Fp2(B, D)
assert mu.conj() == mu_bar

order = p*p - 1
g = 1337
assert gcd(g, order) == g
order_quot = order // g

# E = 1337^31337.  Since gcd(E, order)=1337:
#   mu^inv((E/g) mod order_quot) = lambda^g.
# Then take one g-th root by exponent inv(g mod order_quot).
e_over_g = pow(1337, 31336, order_quot)
h = mu ** pow(e_over_g, -1, order_quot)
lam0 = h ** pow(g, -1, order_quot)
assert lam0 ** pow(1337, 31337, order) == mu

# enumerate the 1337 roots: multiply by GF(p)-roots of unity.
omega = pow(5, (p-1)//g, p)
zeta = 1
trace_candidates = []
for k in range(g):
    lam = lam0 * Fp2(0, zeta)
    tr = lam + lam.conj()
    if tr.is_base() and possible_sum16(tr.base()):
        det = (lam * lam.conj()).base()
        trace_candidates.append((k, lam, tr.base(), det))
    zeta = (zeta * omega) % p

assert len(trace_candidates) == 1
k, lam, trM, detM = trace_candidates[0]

# C = M^E = u*M + v*I by Cayley-Hamilton / eigenvalue interpolation.
u = (mu - mu_bar) * (lam - lam.conj()).inv()
v = mu - u * lam
assert u.is_base() and v.is_base()
u, v = u.base(), v.base()

# 2) Recover a,b from decimal prefixes of C00=u*a+v and C01=u*b.
MIN_ASCII = int.from_bytes(b" "*16, "big")
MAX_ASCII = int.from_bytes(b"~"*16, "big")

def ceil_div(a, b):
    return -((-a)//b)

def round_div(a, b):
    if b < 0:
        a, b = -a, -b
    return (a + b//2)//b if a >= 0 else -((-a + b//2)//b)

def dot(x, y): return x[0]*y[0] + x[1]*y[1]
def norm2(x): return dot(x, x)

def gauss_reduce(b1, b2):
    while True:
        if norm2(b2) < norm2(b1):
            b1, b2 = b2, b1
        m = round_div(dot(b1, b2), norm2(b1))
        if m == 0:
            return b1, b2
        b2 = (b2[0] - m*b1[0], b2[1] - m*b1[1])

def prefix_intervals(prefix):
    pref = int(prefix)
    m = len(prefix)
    for L in range(m, len(str(p-1)) + 1):
        q = 10 ** (L - m)
        lo, hi = pref*q, (pref+1)*q - 1
        if lo <= p-1 and len(str(lo)) == L:
            yield max(0, lo), min(p-1, hi)

def shifted_intervals(prefix, shift):
    for lo, hi in prefix_intervals(prefix):
        lo, hi = (lo - shift) % p, (hi - shift) % p
        if lo <= hi:
            yield lo, hi
        else:
            yield lo, p-1
            yield 0, hi

def solve_mod_interval(mult, lo, hi, blo=MIN_ASCII, bhi=MAX_ASCII):
    """Find b in [blo,bhi] such that lo <= mult*b mod p <= hi."""
    width = hi - lo + 1
    brange = bhi - blo + 1
    S = max(1, width // brange)
    r1, r2 = gauss_reduce((p, 0), (mult % p, S))

    tx, ty = (lo + hi)//2, S*((blo + bhi)//2)
    hx, hy = (hi - lo)//2 + 2, S*((bhi - blo)//2 + 2)
    R = isqrt(hx*hx + hy*hy) + 10

    getcontext().prec = 100
    den = r1[0]*r2[1] - r1[1]*r2[0]
    c1 = int((Decimal(tx*r2[1] - ty*r2[0]) / Decimal(den)).to_integral_value(rounding="ROUND_HALF_EVEN"))
    c2 = int((Decimal(r1[0]*ty - r1[1]*tx) / Decimal(den)).to_integral_value(rounding="ROUND_HALF_EVEN"))
    M1 = R // max(1, isqrt(norm2(r1))) + 50
    M2 = R // max(1, isqrt(norm2(r2))) + 50

    out = set()
    for i in range(c1-M1, c1+M1+1):
        for j in range(c2-M2, c2+M2+1):
            x = i*r1[0] + j*r2[0]
            y = i*r1[1] + j*r2[1]
            if y % S:
                continue
            b = y // S
            if blo <= b <= bhi and lo <= x <= hi and (mult*b - x) % p == 0:
                out.add(b)
    return sorted(out)

def candidates_from_prefix(prefix, mult, shift=0):
    out = []
    for lo, hi in shifted_intervals(prefix, shift % p):
        for x in solve_mod_interval(mult, lo, hi):
            val = (mult*x + shift) % p
            if printable16(x) and str(val).startswith(prefix):
                out.append((x, val))
    # de-duplicate by x
    return list({x: (x, val) for x, val in out}.values())

acands = candidates_from_prefix(P0, u, v)
bcands = candidates_from_prefix(P1, u, 0)
assert len(acands) == 1 and len(bcands) == 1

a, c00 = acands[0]
b, c01 = bcands[0]
d = trM - a
c = ((a*d - detM) % p) * pow(b, -1, p) % p
assert printable16(a) and printable16(b) and printable16(c) and printable16(d)

secret = as16(a) + as16(b) + as16(c) + as16(d)
flag = b"blockChainPTIT{" + secret + b"}"

# 3) Verify against the leaked prefixes by recomputing M^(1337^31337).
def mmul(X, Y):
    return [
        [(X[0][0]*Y[0][0] + X[0][1]*Y[1][0]) % p,
         (X[0][0]*Y[0][1] + X[0][1]*Y[1][1]) % p],
        [(X[1][0]*Y[0][0] + X[1][1]*Y[1][0]) % p,
         (X[1][0]*Y[0][1] + X[1][1]*Y[1][1]) % p],
    ]

def mpow(M, e):
    R = [[1, 0], [0, 1]]
    while e:
        if e & 1:
            R = mmul(R, M)
        M = mmul(M, M)
        e >>= 1
    return R

M = [[a, b], [c, d]]
Cmat = mpow(M, pow(1337, 31337, order))
assert str(Cmat[0][0]).startswith(P0)
assert str(Cmat[0][1]).startswith(P1)

print(f"[+] TRACE_Z = {TRACE_Z}")
print(f"[+] unique root-of-unity index k = {k}")
print(f"[+] a = {as16(a)!r}")
print(f"[+] b = {as16(b)!r}")
print(f"[+] c = {as16(c)!r}")
print(f"[+] d = {as16(d)!r}")
print(f"[+] C00 = {Cmat[0][0]}")
print(f"[+] C01 = {Cmat[0][1]}")
print(f"[+] flag = {flag.decode()}")
