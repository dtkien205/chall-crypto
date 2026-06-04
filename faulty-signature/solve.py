import socket
import re
import math
import sympy as sp
from fpylll import IntegerMatrix, LLL

HOST = "127.0.0.1"
PORT = 7008
X = 2**48


def recv_until(s, token):
    data = b""
    while token not in data:
        part = s.recv(4096)
        if not part:
            break
        data += part
    return data


def poly_mul(a, b):
    res = [0] * (len(a) + len(b) - 1)
    for i in range(len(a)):
        for j in range(len(b)):
            res[i + j] += a[i] * b[j]
    return res


def poly_pow(f, k):
    res = [1]
    for _ in range(k):
        res = poly_mul(res, f)
    return res


def small_root_linear(N, y, X=2**48, m=4, t=4):
    f = [-y, 1]
    polys = []

    for i in range(m):
        g = poly_pow(f, i)
        polys.append([c * (N ** (m - i)) for c in g])

    fm = poly_pow(f, m)
    for i in range(t):
        polys.append([0] * i + fm)

    deg = max(len(g) for g in polys)
    M = IntegerMatrix(len(polys), deg)

    for i, g in enumerate(polys):
        for j, c in enumerate(g):
            M[i, j] = c * (X ** j)

    LLL.reduction(M)
    x = sp.Symbol("x")

    for i in range(M.nrows):
        coeffs = [int(M[i, j]) // (X ** j) for j in range(M.ncols)]
        P = sp.Poly(sum(coeffs[j] * x**j for j in range(len(coeffs))), x)

        if P.is_zero:
            continue

        for r in P.ground_roots():
            r = int(r)
            if 0 <= r < X:
                g = math.gcd(N, y - r)
                if 1 < g < N:
                    return g

    return None


s = socket.create_connection((HOST, PORT))

data = recv_until(s, b"> ")
print(data.decode(errors="ignore"), end="")

m = re.search(rb"N=(\d+), e=(\d+)", data)
N = int(m.group(1))
e = int(m.group(2))

factor = None

for _ in range(10):
    s.sendall(b"\n")
    data = recv_until(s, b"> ")
    print(data.decode(errors="ignore"), end="")

    sig = int(re.search(rb"faulty_sig\s*=\s*(\d+)", data).group(1))

    if factor is None:
        y = pow(sig, e, N)
        factor = small_root_linear(N, y)
        if factor:
            print("[+] factor =", factor)

if factor is None:
    print("[-] failed")
    exit()

s.sendall(str(factor).encode() + b"\n")
print(s.recv(4096).decode(errors="ignore"))
s.close()
