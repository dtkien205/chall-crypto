#!/usr/bin/env python3
import math
import os
import socket
import sys
from typing import Dict, Iterable, List, Tuple

# =========================
# FIXED HOST / PORT
# =========================
HOST = "127.0.0.1"
PORT = 7003

PREFIX = b"blockChainPTIT{"
FLAG_LEN = 50
TARGET_BITS = FLAG_LEN * 8

MAX_SMALL_PRIME = int(os.getenv("MAX_SMALL_PRIME", "10000000"))
CHUNK_SIZE = 2048


def int_to_bytes(x: int) -> bytes:
    if x == 0:
        return b"\x00"
    return x.to_bytes((x.bit_length() + 7) // 8, "big")


def sieve_primes(n: int) -> List[int]:
    """Sinh danh sách prime <= n bằng sieve."""
    if n < 2:
        return []

    primes = [2]
    size = n // 2 + 1
    is_prime = bytearray(b"\x01") * size
    is_prime[0] = 0

    limit = int(n ** 0.5)

    for i in range(1, limit // 2 + 1):
        if is_prime[i]:
            p = 2 * i + 1
            start = (p * p) // 2
            step_count = ((size - 1 - start) // p) + 1
            is_prime[start::p] = b"\x00" * step_count

    for i in range(1, size):
        p = 2 * i + 1
        if is_prime[i] and p <= n:
            primes.append(p)

    return primes


def build_prime_chunks(primes: List[int], chunk_size: int) -> List[Tuple[List[int], int]]:
    """
    Gom prime thành từng chunk.
    Với mỗi N, ta tính gcd(N, tích_prime_trong_chunk)
    để tìm nhanh chunk nào chứa factor của N.
    """
    chunks = []

    for i in range(0, len(primes), chunk_size):
        part = primes[i:i + chunk_size]

        prod = 1
        for p in part:
            prod *= p

        chunks.append((part, prod))

    return chunks


def read_until(sock_file, marker: bytes) -> bytes:
    data = b""

    while marker not in data:
        ch = sock_file.read(1)

        if not ch:
            raise EOFError("connection closed")

        data += ch

    return data


def read_instance(sock_file) -> Tuple[int, int, int]:
    read_until(sock_file, b"N = ")
    N = int(sock_file.readline().strip())

    read_until(sock_file, b"e = ")
    e = int(sock_file.readline().strip())

    read_until(sock_file, b"c = ")
    c = int(sock_file.readline().strip())

    return N, e, c


def small_prime_factors(N: int, chunks: List[Tuple[List[int], int]]) -> Iterable[int]:
    """Tìm các prime nhỏ chia hết cho N."""
    for primes, prod in chunks:
        g = math.gcd(N, prod)

        if g == 1:
            continue

        for p in primes:
            if g % p == 0:
                yield p


def recover_mod_prime(p: int, e: int, c: int) -> int:
    """
    Recover m mod p từ:
        c = m^e mod p

    Vì p nhỏ, ta làm trong modulo p.
    Theo Fermat, cần đảo e theo modulo p - 1.
    """
    if p == 2:
        return c % 2

    d = pow(e % (p - 1), -1, p - 1)
    return pow(c % p, d, p)


def crt_add(x: int, M: int, a: int, m: int) -> Tuple[int, int]:
    """
    Gộp hệ:
        x = x mod M
        x = a mod m

    Điều kiện: gcd(M, m) = 1.
    """
    t = ((a - x) % m) * pow(M % m, -1, m) % m

    x = x + M * t
    M *= m

    return x % M, M


def main() -> None:
    print(f"[+] generating small primes up to {MAX_SMALL_PRIME}...")

    primes = sieve_primes(MAX_SMALL_PRIME)
    chunks = build_prime_chunks(primes, CHUNK_SIZE)

    print(f"[+] primes: {len(primes)}, chunks: {len(chunks)}")
    print(f"[+] connecting to {HOST}:{PORT}")

    x = 0
    M = 1
    seen: Dict[int, int] = {}

    with socket.create_connection((HOST, PORT)) as sock:
        sock_file = sock.makefile("rb", buffering=0)

        while M.bit_length() <= TARGET_BITS:
            N, e, c = read_instance(sock_file)

            found = 0

            for p in small_prime_factors(N, chunks):
                a = recover_mod_prime(p, e, c)

                if p in seen:
                    continue

                seen[p] = a
                x, M = crt_add(x, M, a, p)
                found += 1

            if found:
                print(f"[+] found {found} new factor(s), CRT modulus bits = {M.bit_length()}")

            read_until(sock_file, b"(yes/no): ")

            if M.bit_length() <= TARGET_BITS:
                sock.sendall(b"yes\n")
            else:
                sock.sendall(b"no\n")
                break

    flag = int_to_bytes(x)

    print("[+] flag:", flag.decode(errors="ignore"))


if __name__ == "__main__":
    main()