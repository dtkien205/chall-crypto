# Writeup - Double Dream

## 1. Đọc source

Challenge tạo khóa như sau:

```python
key = b"Dream_" + os.urandom(4) + b"Hacker"
key1 = key[:8]
key2 = key[8:]
```

DES cần key dài 8 bytes. Vì vậy:

```text
key1 = b"Dream_" + 2 bytes đầu của os.urandom(4)
key2 = 2 bytes cuối của os.urandom(4) + b"Hacker"
```

Nói cách khác:

```text
key1 = b"Dream_" + xx
key2 = yy + b"Hacker"
```

Trong đó `xx` và `yy` đều dài 2 bytes.

Vậy mỗi khóa chỉ có:

```text
2^16 = 65536 khả năng
```

## 2. Hiểu hàm mã hóa

Server tạo hai DES cipher:

```python
cipher1 = DES.new(key1, DES.MODE_ECB)
cipher2 = DES.new(key2, DES.MODE_ECB)
```

Hàm mã hóa:

```python
encrypt = lambda x: cipher2.encrypt(cipher1.encrypt(x))
```

Tức là:

```text
C = E_key2(E_key1(P))
```

Hàm giải mã:

```python
decrypt = lambda x: cipher1.decrypt(cipher2.decrypt(x))
```

Tức là:

```text
P = D_key1(D_key2(C))
```

## 3. Dữ liệu known plaintext

Server cho hint:

```python
encrypt(b"DreamHack_blocks")
```

Ta có một cặp known plaintext/ciphertext:

```text
P = b"DreamHack_blocks"
C = hint từ server
```

Vì DES block size là 8 bytes, plaintext này dài 16 bytes, hợp lệ cho ECB.

## 4. Vì sao không brute-force 4 bytes trực tiếp?

Nếu brute-force trực tiếp toàn bộ 4 bytes random, ta cần thử:

```text
2^32 khả năng
```

Điều này không phù hợp với giới hạn 15 giây.

Nhưng vì đây là Double DES, ta có thể dùng Meet-in-the-Middle.

## 5. Ý tưởng Meet-in-the-Middle

Ta biết:

```text
C = E_key2(E_key1(P))
```

Đặt giá trị trung gian:

```text
M = E_key1(P)
```

Khi đó:

```text
C = E_key2(M)
```

Suy ra:

```text
M = D_key2(C)
```

Vậy ta có thể tìm `M` từ hai phía:

+ Phía key1: thử tất cả `key1`, tính `E_key1(P)`, lưu vào dictionary.
+ Phía key2: thử tất cả `key2`, tính `D_key2(C)`, kiểm tra có xuất hiện trong dictionary không.

Nếu trùng nhau, ta tìm được cặp key hợp lệ.

## 6. Độ phức tạp

Số phép thử:

```text
2^16 cho key1 + 2^16 cho key2
```

Tổng khoảng:

```text
131072 phép DES
```

Con số này đủ nhỏ để chạy bằng Python trong thời gian ngắn.

Bộ nhớ cần dùng là dictionary chứa khoảng `65536` giá trị trung gian.

## 7. Tạo payload lấy flag

Server kiểm tra:

```python
if decrypt(msg) == b"give_me_the_flag":
    print(flag)
```

Nghĩa là ta cần gửi ciphertext `msg` sao cho:

```text
D_key1(D_key2(msg)) = b"give_me_the_flag"
```

Do đó ta phải mã hóa target plaintext theo đúng thứ tự encrypt của server:

```text
msg = E_key2(E_key1(b"give_me_the_flag"))
```

Rồi gửi `msg.hex()` cho server.

## 8. Full solve script

```python
#!/usr/bin/env python3
from Crypto.Cipher import DES
import socket
import re
import sys

HOST = sys.argv[1] if len(sys.argv) > 1 else "localhost"
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8573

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
```

![alt text](image.png)

