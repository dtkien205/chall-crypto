#!/usr/bin/env python3
from hashlib import sha256
from string import ascii_lowercase

from Crypto.Util.number import bytes_to_long
from pwn import remote, context
from fpylll import IntegerMatrix, LLL, BKZ


# =========================
# FIXED HOST / PORT
# =========================
HOST = "127.0.0.1"
PORT = 7002


# =========================
# CHALLENGE PARAMS
# =========================
context.log_level = "error"

p = 0x05ab035976b887b505bfcc20df74d9ab3d4a50cb87f5cede0d

FLAG_LEN = 55
PREFIX = "blockChainPTIT{"
ALPHABET = ascii_lowercase + "_"
AVG_VALUE = 106


def bkz_reduce(mat, block_size):
    """
    Reduce integer lattice matrix using LLL + BKZ.
    """
    B = IntegerMatrix.from_matrix([[int(x) for x in row] for row in mat])

    LLL.reduction(B)
    BKZ.reduction(B, BKZ.Param(block_size=min(block_size, B.nrows)))

    return [
        [int(B[i, j]) for j in range(B.ncols)]
        for i in range(B.nrows)
    ]


def scale_columns(mat, scales):
    return [
        [int(row[j]) * int(scales[j]) for j in range(len(scales))]
        for row in mat
    ]


def unscale_row(row, scales):
    out = []

    for x, s in zip(row, scales):
        if x % s != 0:
            return None

        out.append(x // s)

    return out


def collect_signatures(n=10, msg=b"ciao"):
    io = remote(HOST, PORT)

    hs = []
    rs = []
    ss = []

    for _ in range(n):
        io.recvuntil(b"> ")
        io.sendline(b"1")

        io.recvuntil(b": ")
        io.sendline(msg)

        io.recvuntil(b"R = (")
        r = int(io.recvuntil(b", ")[:-2])

        io.recvuntil(b"s = ")
        s = int(io.recvline().strip())

        h = int(sha256(msg).hexdigest(), 16)

        hs.append(h)
        rs.append(r)
        ss.append(s)

    io.close()

    return hs, rs, ss


def recover_d(hs, rs, ss):
    """
    Recover private key d from equations:

        s_i * k_i1 - h_i * k_i2 - d * r_i = 0 mod p

    Unknowns:

        d, k0_1, k0_2, k1_1, k1_2, ...

    k_i1 and k_i2 are 32-bit values because they come from CRC32.
    """
    n = len(hs)
    m = 1 + 2 * n

    basis = []

    # Row for variable d
    row = [-rs[i] for i in range(n)] + [1] + [0] * (m - 1)
    basis.append(row)

    # Rows for nonce variables k_i1 and k_i2
    for i in range(n):
        row = [0] * n + [0] * m
        row[i] = ss[i]
        row[n + 1 + 2 * i] = 1
        basis.append(row)

        row = [0] * n + [0] * m
        row[i] = -hs[i]
        row[n + 1 + 2 * i + 1] = 1
        basis.append(row)

    # Modulus rows
    for i in range(n):
        row = [0] * n + [0] * m
        row[i] = p
        basis.append(row)

    # Simulate Sage scaling:
    #
    # ws = diagonal_matrix([1]*n + [p] + [1<<32]*2*n)
    # L /= ws
    #
    # In fpylll we need integer matrix, so multiply each column
    # by a common denominator C / ws[j].
    C = p * (1 << 32)

    scales = [C] * n + [1 << 32] + [p] * (2 * n)

    scaled_basis = scale_columns(basis, scales)
    reduced = bkz_reduce(scaled_basis, block_size=40)

    for row_scaled in reduced:
        row = unscale_row(row_scaled, scales)

        if row is None:
            continue

        if not all(x == 0 for x in row[:n]):
            continue

        if all(x < 0 for x in row[n:]):
            row = [-x for x in row]

        d = row[n]
        ks = row[n + 1:]

        if d.bit_length() <= 150:
            continue

        if not all(1 < abs(x).bit_length() <= 32 for x in ks):
            continue

        ok = True

        for i in range(n):
            lhs = ss[i] * ks[2 * i] - hs[i] * ks[2 * i + 1] - d * rs[i]

            if lhs % p != 0:
                ok = False
                break

        if ok:
            return d

    raise RuntimeError("Could not recover d. Try more signatures or bigger BKZ block size.")


def recover_flag(d):
    allowed = set(ALPHABET.encode())

    for first_char in ALPHABET:
        known_format = PREFIX + first_char

        base = (
            bytes_to_long(known_format.encode())
            << (8 * (FLAG_LEN - len(known_format)))
        ) + ord("}")

        m_ = (d - base) % p

        unknown_len = FLAG_LEN - (len(known_format) + 1)

        coeffs = [
            256 ** (unknown_len - i)
            for i in range(unknown_len)
        ]

        const = AVG_VALUE * sum(coeffs) - m_

        basis = []

        for i, coef in enumerate(coeffs):
            row = [coef] + [0] * unknown_len + [0]
            row[1 + i] = 1
            basis.append(row)

        basis.append([const] + [0] * unknown_len + [1])
        basis.append([-p] + [0] * unknown_len + [0])

        scales = [16] + [1] * unknown_len + [16]

        scaled_basis = scale_columns(basis, scales)
        reduced = bkz_reduce(scaled_basis, block_size=100)

        for row_scaled in reduced:
            row = unscale_row(row_scaled, scales)

            if row is None:
                continue

            if abs(row[-1]) != 1 or row[0] != 0:
                continue

            sign = row[-1]
            offsets = [sign * x for x in row[1:-1]]

            try:
                middle = bytes([x + AVG_VALUE for x in offsets])
            except ValueError:
                continue

            if not all(x in allowed for x in middle):
                continue

            flag = known_format.encode() + middle + b"}"

            if bytes_to_long(flag) % p == d:
                return flag

    raise RuntimeError("Could not recover flag. Check FLAG_LEN / PREFIX / alphabet.")


def main():
    print(f"[+] connecting to {HOST}:{PORT}")

    hs, rs, ss = collect_signatures(n=10, msg=b"ciao")

    print("[+] signatures collected:", len(hs))

    d = recover_d(hs, rs, ss)

    print("[+] found d:", d)

    flag = recover_flag(d)

    print("[+] flag:", flag.decode())


if __name__ == "__main__":
    main()