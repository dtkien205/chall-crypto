#!/usr/bin/env python3
from Crypto.Cipher import DES
import socket
import re
import sys

HOST = "localhost"
PORT = 8573

KNOWN_PLAIN = b"DreamHack_blocks"
TARGET = b"give_me_the_flag"


def recv_until(sock, marker: bytes) -> bytes:
    data = b""
    while marker not in data:
        chunk = sock.recv(4096)
        if not chunk:
            break
        data += chunk
    return data


def recover_keys(hint_ct: bytes):
    table = {}

    # key1 = b"Dream_" + 2 unknown bytes
    for x in range(0x10000):
        key1 = b"Dream_" + x.to_bytes(2, "big")
        cipher1 = DES.new(key1, DES.MODE_ECB)
        mid = cipher1.encrypt(KNOWN_PLAIN)
        table[mid] = key1

    # key2 = 2 unknown bytes + b"Hacker"
    for y in range(0x10000):
        key2 = y.to_bytes(2, "big") + b"Hacker"
        cipher2 = DES.new(key2, DES.MODE_ECB)
        mid = cipher2.decrypt(hint_ct)

        if mid in table:
            return table[mid], key2

    raise RuntimeError("key not found")


def main():
    sock = socket.create_connection((HOST, PORT))

    banner = recv_until(sock, b"Send your encrypted message(hex) > ")
    print(banner.decode(errors="ignore"), end="")

    m = re.search(rb"Hint for you :> ([0-9a-fA-F]+)", banner)
    if not m:
        raise RuntimeError("cannot parse hint")

    hint_ct = bytes.fromhex(m.group(1).decode())

    key1, key2 = recover_keys(hint_ct)
    print("[+] key1 =", key1)
    print("[+] key2 =", key2)

    cipher1 = DES.new(key1, DES.MODE_ECB)
    cipher2 = DES.new(key2, DES.MODE_ECB)

    payload = cipher2.encrypt(cipher1.encrypt(TARGET))
    print("[+] payload =", payload.hex())

    sock.sendall(payload.hex().encode() + b"\n")

    result = sock.recv(4096)
    print(result.decode(errors="ignore"))

    sock.close()


if __name__ == "__main__":
    main()
