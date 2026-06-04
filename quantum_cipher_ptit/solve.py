#!/usr/bin/env python3
import socket, os, time, types
import numpy as np

HOST, PORT = "127.0.0.1", 9100
PREFIX = "block"
RESTARTS, ITERS = 8, 300

N, R, BS = 8, 12, 256
K = [3, 1, 6, 0, 5, 4, 7, 2]
P = [5, 2, 7, 0, 3, 1, 4, 6]
E = [(0, 3), (4, 5), (7, 2), (1, 6)]

c, s = np.cos(np.pi / 30), np.sin(np.pi / 30)
RY = np.array([[c, -s], [s, c]], complex)

ISWAP = np.array([[1, 0, 0, 0],
                  [0, 0, 1j, 0],
                  [0, 1j, 0, 0],
                  [0, 0, 0, 1]], complex)

c, s = np.cos(np.pi / (2 * np.e)), np.sin(np.pi / (2 * np.e))
RZX = np.array([[c, 0, -1j * s, 0],
                [0, c, 0, 1j * s],
                [-1j * s, 0, c, 0],
                [0, 1j * s, 0, c]], complex)


def g1(st, m, q):
    M = st.shape[0]
    a = st.reshape((M,) + (2,) * N)
    ax = 1 + N - 1 - q
    a = np.moveaxis(a, ax, -1) @ m.T
    return np.moveaxis(a, -1, ax).reshape(M, BS)


def g2(st, m, q0, q1):
    M = st.shape[0]
    a = st.reshape((M,) + (2,) * N)
    ax0, ax1 = 1 + N - 1 - q0, 1 + N - 1 - q1
    a = np.moveaxis(a, [ax1, ax0], [-2, -1])
    sh = a.shape
    a = (a.reshape(-1, 4) @ m.T).reshape(sh)
    return np.moveaxis(a, [-2, -1], [ax1, ax0]).reshape(M, BS)


def enc_batch(secs, xs):
    secs = np.asarray(secs, dtype=np.uint8)
    C, L = len(secs), len(xs)

    st = np.zeros((C, L, BS), complex)
    for j, x in enumerate(xs):
        st[:, j, x] = 1

    st = st.reshape(C * L, BS)

    for r in range(R):
        col = secs[:, r]

        for i in range(N):
            mask = ((col >> K[i]) & 1).astype(bool)
            if mask.any():
                rows = np.repeat(mask, L)
                st[rows] = g1(st[rows], RY, i)

        for i in range(N):
            st = g2(st, ISWAP, P[i], P[(i + 1) % N])

        for a, b in E:
            st = g2(st, RZX, a, b)

    return st.reshape(C, L, BS)


def enc(sec, x):
    return enc_batch(np.frombuffer(sec, dtype=np.uint8).reshape(1, 12), [x])[0, 0]


def losses(secs, xs, tg):
    d = enc_batch(secs, xs) - tg[None]
    return np.sum(np.abs(d) ** 2, axis=(1, 2))


def candidates(sec):
    b = np.frombuffer(sec, dtype=np.uint8).copy()
    out = np.tile(b, (96, 1))

    for i in range(96):
        out[i, i // 8] ^= 1 << (i % 8)

    return out


def search(kp):
    xs = [x for x, _ in kp]
    tg = np.array([y for _, y in kp], complex)

    best, bl = None, 1e99

    for r in range(RESTARTS):
        sec = os.urandom(12)
        cur = losses(np.frombuffer(sec, dtype=np.uint8).reshape(1, 12), xs, tg)[0]
        print(f"[+] restart {r}, init loss={cur:.3e}", flush=True)

        for _ in range(ITERS):
            cs = candidates(sec)
            ls = losses(cs, xs, tg)
            i = int(np.argmin(ls))

            if ls[i] >= cur:
                break

            sec, cur = bytes(cs[i]), float(ls[i])

            if cur < 1e-6:
                break

        print(f"[+] restart {r}, final loss={cur:.3e}", flush=True)

        if cur < bl:
            best, bl = sec, cur

        if bl < 1e-6:
            break

    return best, bl


def ru(s, tok=b"> ", timeout=300):
    s.settimeout(timeout)
    d = b""

    while tok not in d:
        p = s.recv(65536)
        if not p:
            break
        d += p

    return d


def read_list(s, timeout=1200):
    s.settimeout(timeout)
    d = b""

    while b"]" not in d:
        p = s.recv(65536)
        if not p:
            break
        d += p

    return d


def parse(b):
    t = b.decode(errors="ignore")
    l = t.find("[")
    r = t.find("]", l)

    if l == -1 or r == -1:
        print(t)
        raise Exception("khong parse duoc ciphertext")

    raw = t[l:r + 1]
    ns = types.SimpleNamespace(complex128=lambda x: complex(x))
    return np.array(eval(raw, {"__builtins__": {}}, {"np": ns}), complex)


def get():
    print(f"[+] connect {HOST}:{PORT}")

    with socket.create_connection((HOST, PORT), timeout=20) as s:
        ru(s, b"> ", 60)

        s.sendall(b"1\n")
        ru(s, b"one hex byte", 60)
        s.sendall(b"ff\n")
        q = parse(read_list(s, 600))

        s.sendall(b"2\n")
        f = parse(read_list(s, 1200))

    return q.reshape(-1, BS), f.reshape(-1, BS)


def main():
    q, f = get()
    print(f"[+] query blocks={len(q)}, flag blocks={len(f)}")

    kp = [(0x00, q[0]), (0xff, q[1])]
    kp += [(ord(ch), f[i]) for i, ch in enumerate(PREFIX)]
    kp += [(ord("}"), f[-1])]

    print(f"[+] known pairs={len(kp)}")

    t = time.time()
    sec, l = search(kp)

    print(f"[+] time={time.time() - t:.1f}s loss={l:.3e}")
    print(f"[+] secret={sec.hex()}")

    cols = np.array([enc(sec, i) for i in range(256)])
    flag = bytes(int(np.argmax(np.abs(cols.conj() @ c))) for c in f)

    print(f"[+] flag={flag!r}")

if __name__ == "__main__":
    main()