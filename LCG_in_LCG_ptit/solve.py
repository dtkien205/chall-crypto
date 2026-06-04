#!/usr/bin/env python3
import ast
import re
import socket
import sys
from collections import defaultdict


def recv_instance(host: str, port: int) -> str:
    data = b""

    with socket.create_connection((host, port), timeout=10) as sock:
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


def parse_instance(text: str):
    p_match = re.search(r"p\s*=\s*(\d+)", text)
    leak_match = re.search(r"leak\s*=\s*(\[[\s\S]*?\])", text)
    ct_match = re.search(r"ct\s*=\s*(\[[\s\S]*?\])", text)

    if not p_match or not leak_match or not ct_match:
        print("[!] Raw data from server:")
        print(text)
        raise ValueError("Cannot parse p, leak, ct from server output")

    p = int(p_match.group(1))
    leak = ast.literal_eval(leak_match.group(1))
    ct = ast.literal_eval(ct_match.group(1))

    return p, leak, ct


def find_affine_groups(p, leak):
    """
    Each known transition is:
        leak[i] -> leak[i+1]

    If two transitions use the same affine map, then:
        y = a*x + b mod p
    """
    trans = [(leak[i], leak[i + 1]) for i in range(len(leak) - 1)]

    lines = defaultdict(set)

    for i in range(len(trans)):
        x1, y1 = trans[i]

        for j in range(i + 1, len(trans)):
            x2, y2 = trans[j]

            dx = (x2 - x1) % p
            dy = (y2 - y1) % p

            if dx == 0:
                continue

            a = dy * pow(dx, -1, p) % p
            b = (y1 - a * x1) % p

            lines[(a, b)].add(i)
            lines[(a, b)].add(j)

    # Real affine maps appear in several transitions.
    # Random lines usually contain only two transitions.
    real = [(ab, sorted(idxs)) for ab, idxs in lines.items() if len(idxs) >= 3]
    real.sort(key=lambda x: min(x[1]))

    owner = {}

    for ab, idxs in real:
        for idx in idxs:
            owner[idx] = ab

    assert len(owner) == len(trans), "Could not group all transitions"

    seq = [owner[i] for i in range(len(trans))]
    return seq


def find_period(seq):
    for T in range(1, len(seq) + 1):
        ok = True

        for i in range(len(seq)):
            if seq[i] != seq[i % T]:
                ok = False
                break

        if ok:
            return T

    return len(seq)


def solve(p, leak, ct):
    seq = find_affine_groups(p, leak)
    period = find_period(seq)
    pattern = seq[:period]

    print("[+] recovered period:", period)

    state = leak[-1]
    ks = []

    # There are len(seq) known transitions:
    # leak[0] -> leak[1], ..., leak[28] -> leak[29].
    # The first byte of ct uses the next transition after these known transitions.
    for i in range(len(ct)):
        a, b = pattern[(len(seq) + i) % period]
        state = (a * state + b) % p
        ks.append(state & 0xFF)

    flag = bytes(c ^ k for c, k in zip(ct, ks))
    return flag


def main():
    host = sys.argv[1] if len(sys.argv) >= 2 else "127.0.0.1"
    port = int(sys.argv[2]) if len(sys.argv) >= 3 else 1337

    print(f"[+] connecting to {host}:{port}")

    text = recv_instance(host, port)
    p, leak, ct = parse_instance(text)

    print("[+] received fixed instance from service")
    print("[+] leak length:", len(leak))
    print("[+] ct length:", len(ct))

    flag = solve(p, leak, ct)

    print("[+] flag:", flag.decode())


if __name__ == "__main__":
    main()
