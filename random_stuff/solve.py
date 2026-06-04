# Part 1
# Solve script giữ nguyên logic cũ, chỉ thêm phần nhận dữ liệu từ nc service.

import ast
import re
import socket

from Crypto.Util.number import inverse, long_to_bytes
from hashlib import sha256
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad


HOST = "127.0.0.1"
PORT = 1338


def recv_from_nc():
    data = b""

    with socket.create_connection((HOST, PORT), timeout=10) as sock:
        sock.settimeout(2)

        while True:
            try:
                chunk = sock.recv(4096)
            except socket.timeout:
                break

            if not chunk:
                break

            data += chunk

            if b"Good luck!" in data:
                break

    return data.decode(errors="replace")


def parse_data(text):
    enc_match = re.search(r"enc\s*=\s*(b'.*?')", text, re.S)
    a_match = re.search(r"a\s*=\s*(\d+)", text)
    c_match = re.search(r"c\s*=\s*(\d+)", text)
    m_match = re.search(r"m\s*=\s*(\d+)", text)
    t_match = re.search(r"lcg\.next\(\)\s*=\s*(\d+)", text)
    hex_match = re.search(r"hex_ct\s*=\s*['\"]([0-9a-fA-F]+)['\"]", text)

    if not all([enc_match, a_match, c_match, m_match, t_match, hex_match]):
        print("[!] Raw data:")
        print(text)
        raise ValueError("Cannot parse enc, a, c, m, lcg.next(), hex_ct")

    enc = ast.literal_eval(enc_match.group(1))
    a = int(a_match.group(1))
    c = int(c_match.group(1))
    m = int(m_match.group(1))
    t = int(t_match.group(1))
    hex_ct = hex_match.group(1)

    return enc, a, c, m, t, hex_ct


raw = recv_from_nc()
enc, a, c, m, t, hex_ct = parse_data(raw)

e = 65537

ainv = inverse(a, m)
einv = inverse(e, m-1)  # tồn tại trong instance này

base = t << 20
seed = None

for r in range(1 << 20):
    S1 = base + r
    X = (ainv * ((S1 - c) % m)) % m
    S = pow(X, einv, m)
    if S < (1 << 50):
        if ((a * pow(S, e, m) + c) % m) == S1:
            seed = S
            break

if seed is None:
    raise RuntimeError("seed not found")

key = sha256(long_to_bytes(seed)).digest()
pt = unpad(AES.new(key, AES.MODE_ECB).decrypt(enc), 16)

y = bytes.fromhex(hex_ct)


def g(v):
    v &= 0xFF
    v ^= v >> 4; v &= 0xFF
    v ^= v >> 3; v &= 0xFF
    v ^= v >> 2; v &= 0xFF
    v ^= v >> 1; v &= 0xFF
    return v


# build inverse table
inv = [0]*256
for b in range(256):
    inv[g(b)] = b

x = []
for i, yi in enumerate(y):
    zi = inv[yi]
    xi = zi if i == 0 else (zi ^ y[i-1])
    x.append(xi)

print(pt.decode() + bytes(x).decode())