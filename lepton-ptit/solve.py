import socket, random, hashlib
from Crypto.Cipher import AES

HOST = "127.0.0.1"
PORT = 7005

ells = [3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67,
        71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139,
        149, 151, 157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223,
        227, 229, 233, 239, 241, 251, 257, 263, 269, 271, 277, 281, 283, 293,
        307, 311, 313, 317, 331, 337, 347, 349, 353, 359, 367, 373, 587]

L = 1
for q in ells:
    L *= q

p = 4 * L - 1
ORDER = p + 1
O = None


def inv(x):
    return pow(x % p, -1, p)


def sqrt_mod(x):
    x %= p
    y = pow(x, (p + 1) // 4, p)
    return y if y * y % p == x else None


def add(E, P, Q):
    if P is O:
        return Q
    if Q is O:
        return P

    A, B, C = E
    x1, y1 = P
    x2, y2 = Q

    if x1 == x2 and (y1 + y2) % p == 0:
        return O

    if P == Q:
        m = (3 * x1 * x1 + 2 * A * x1 + B) * inv(2 * y1) % p
    else:
        m = (y2 - y1) * inv(x2 - x1) % p

    x3 = (m * m - A - x1 - x2) % p
    y3 = (m * (x1 - x3) - y1) % p

    return x3, y3


def mul(E, P, n):
    R = O

    while n:
        if n & 1:
            R = add(E, R, P)

        P = add(E, P, P)
        n >>= 1

    return R


def rand_point(E):
    A, B, C = E

    while True:
        x = random.randrange(p)
        rhs = (x * x * x + A * x * x + B * x + C) % p
        y = sqrt_mod(rhs)

        if y is not None:
            return x, y


def point_l(E, l):
    while True:
        P = mul(E, rand_point(E), ORDER // l)

        if P is not O:
            return P


def kernel_points(E, K, l):
    P = K
    out = []

    for _ in range(1, l):
        out.append(P)
        P = add(E, P, K)

    return out


def velu(E, P, ker):
    if P is O:
        return O

    x, y = P

    for Q in ker:
        S = add(E, P, Q)

        if S is O:
            return O

        x = (x + S[0] - Q[0]) % p
        y = (y + S[1] - Q[1]) % p

    return x, y


def image_curve(E, ker):
    A, B, C = E
    pts = []

    while len(pts) < 2:
        R = rand_point(E)
        S = velu(E, R, ker)

        if S is O:
            continue

        if pts and pts[0][0] == S[0]:
            continue

        pts.append(S)

    x1, y1 = pts[0]
    x2, y2 = pts[1]

    d1 = (y1 * y1 - x1 * x1 * x1 - A * x1 * x1) % p
    d2 = (y2 * y2 - x2 * x2 * x2 - A * x2 * x2) % p

    B2 = (d1 - d2) * inv(x1 - x2) % p
    C2 = (d1 - B2 * x1) % p

    return A, B2, C2


def full_kernel(E, factors):
    n = 1

    for q in factors:
        n *= q

    while True:
        K = mul(E, rand_point(E), ORDER // n)

        if K is O:
            continue

        ok = True

        for q in factors:
            if mul(E, K, n // q) is O:
                ok = False
                break

        if ok:
            return K, n


def two_torsion(E):
    A, B, C = E

    # Ban đầu challenge dùng curve dạng:
    # y^2 = x^3 + A*x^2 + x
    #
    # Khi đó x = 0 luôn cho điểm 2-torsion (0, 0).
    # Hai nghiệm còn lại đến từ phương trình:
    # x^2 + A*x + 1 = 0
    #
    # Tuy nhiên không phải lúc nào A^2 - 4 cũng là quadratic residue mod p.
    # Nếu sqrt_mod(A^2 - 4) trả về None mà vẫn cộng trừ sẽ lỗi:
    # TypeError: unsupported operand type(s) for +: 'int' and 'NoneType'
    roots = [(0, 0)]

    d = sqrt_mod(A * A - 4)

    if d is not None:
        r1 = (-A + d) * inv(2) % p
        r2 = (-A - d) * inv(2) % p

        roots.append((r1, 0))
        roots.append((r2, 0))

    return roots


def walk(E, P, bits):
    factors = [ells[i] for i, b in enumerate(bits) if b]
    roots = two_torsion(E)

    if not factors:
        return E, P, roots

    K, n = full_kernel(E, factors)

    for l in factors:
        Kl = mul(E, K, n // l)
        ker = kernel_points(E, Kl, l)

        P2 = velu(E, P, ker)
        roots2 = [velu(E, R, ker) for R in roots]
        K2 = velu(E, K, ker) if n != l else O
        E2 = image_curve(E, ker)

        E, P, roots, K = E2, P2, roots2, K2
        n //= l

    return E, P, roots


def read_until(f, marker):
    data = b""

    while marker not in data:
        c = f.read(1)

        if not c:
            raise EOFError("connection closed")

        data += c

    return data


def get_round(f):
    read_until(f, b"curve: ")
    A = int(f.readline().strip())
    read_until(f, b"curve\n")

    return A


def try_decrypt(E, Q, roots, ct):
    A, B, C = E
    qx, qy = Q
    tried = set()

    for R in roots:
        if R is O:
            continue

        r, _ = R

        fp = (3 * r * r + 2 * A * r + B) % p
        s = sqrt_mod(fp)

        if s is None:
            continue

        for ss in {s, (-s) % p}:
            x = (qx - r) * inv(ss) % p

            if x in tried:
                continue

            tried.add(x)

            key = hashlib.sha256(str(x).encode()).digest()
            pt = AES.new(key, AES.MODE_ECB).decrypt(ct)

            if b"blockChainPTIT{" in pt or b"TRX{" in pt:
                print(pt)
                return True

    return False


def main():
    bits = []
    last = None

    s = socket.create_connection((HOST, PORT))
    f = s.makefile("rb", buffering=0)

    for i, l in enumerate(ells):
        A = get_round(f)
        E = (A, 1, 0)
        P = point_l(E, l)

        s.sendall(f"{P[0]},{P[1]}\n".encode())
        res = f.readline().strip()

        if b"Invalid" in res:
            bits.append(1)
        else:
            bits.append(0)
            last = (E, P, bytes.fromhex(res.decode()))

        print(i, bits[-1])

    s.close()

    if last is None:
        print("No usable ciphertext round found")
        return

    E, P, ct = last
    Ef, Q, roots = walk(E, P, bits)

    if not try_decrypt(Ef, Q, roots, ct):
        print("decrypt failed")


if __name__ == "__main__":
    main()