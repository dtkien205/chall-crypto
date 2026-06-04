#!/usr/bin/env python3
from Crypto.Cipher import DES
import signal
import os

KNOWN_PLAIN = b"DreamHack_blocks"
TARGET_PLAIN = b"give_me_the_flag"


def read_flag() -> bytes:
    with open("flag", "rb") as f:
        return f.read().strip()


if __name__ == "__main__":
    signal.alarm(15)

    flag = read_flag()

    # Full key: b"Dream_" + 4 random bytes + b"Hacker"
    # key1 gets the first 2 random bytes; key2 gets the last 2 random bytes.
    key = b"Dream_" + os.urandom(4) + b"Hacker"
    key1 = key[:8]
    key2 = key[8:]

    cipher1 = DES.new(key1, DES.MODE_ECB)
    cipher2 = DES.new(key2, DES.MODE_ECB)

    encrypt = lambda x: cipher2.encrypt(cipher1.encrypt(x))
    decrypt = lambda x: cipher1.decrypt(cipher2.decrypt(x))

    print("4-byte Brute-forcing is easy. But can you do it in 15 seconds?", flush=True)
    print(f"Hint for you :> {encrypt(KNOWN_PLAIN).hex()}", flush=True)

    try:
        msg = bytes.fromhex(input("Send your encrypted message(hex) > ").strip())
    except Exception:
        print("Invalid hex!", flush=True)
        raise SystemExit

    if len(msg) % 8 != 0:
        print("Invalid length!", flush=True)
        raise SystemExit

    if decrypt(msg) == TARGET_PLAIN:
        print(flag.decode(errors="ignore"), flush=True)
    else:
        print("Nope!", flush=True)
