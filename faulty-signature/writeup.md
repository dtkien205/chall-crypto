# Write-up: faulty-signature

## Thông tin bài

- **Tên bài:** faulty-signature
- **Thể loại:** Crypto
- **Độ khó đề xuất:** Medium
- **Flag format:** `blockChainPTIT{}`
- **Flag:** `blockChainPTIT{faulty_rsa_crt_signature_leaks_prime}`

---

## 1. Tổng quan bài

Challenge cung cấp một service ký RSA.

Khi kết nối, server sinh RSA key mới và in public key:

```text
pub = Pubkey(N=..., e=65537)
```

Sau đó server cho phép người chơi gửi 10 message dạng hex. Với mỗi message, server trả về một chữ ký lỗi:

```text
faulty_sig = ...
```

Cuối cùng, nếu người chơi gửi đúng `p` hoặc `q`, server sẽ trả về flag.

---

## 2. Phân tích source

RSA private key được tối ưu bằng CRT:

```python
dp = d % (p - 1)
dq = d % (q - 1)
qinv = pow(q, -1, p)
```

Khi ký, server tính riêng chữ ký theo modulo `p` và modulo `q`:

```python
s_p = pow(msg_p, dp, priv.p)
s_q = pow(msg_q, priv.dq, priv.q)
```

Sau đó ghép lại bằng CRT để thu được chữ ký cuối cùng.

Điểm yếu nằm ở đoạn fault:

```python
if is_faulty:
    dp = priv.dp ^ (1 << rand.randint(0, bits - 1))
```

Nghĩa là mỗi lần ký, một bit trong `dp` bị đảo. Vì chỉ `dp` bị lỗi, phần tính theo modulo `p` bị sai, còn phần tính theo modulo `q` vẫn đúng.

---

## 3. Tận dụng chữ ký lỗi

Gọi chữ ký lỗi là `s` và message sau khi hash là `m`.

Do phần modulo `q` không bị lỗi, ta có:

```text
s^e ≡ m mod q
```

Suy ra:

```text
q | (s^e - m)
```

Nếu biết `m`, ta có thể lấy:

```text
gcd(N, s^e - m)
```

để recover `q`.

Vấn đề là server không trả trực tiếp `m`.

---

## 4. Vì sao chọn message rỗng?

Hàm hash của server là:

```python
res = hashlib.sha256(msg + rand.randbytes(8)).digest()
return int.from_bytes(msg + res[:6], "big")
```

Nếu ta gửi message rỗng:

```text
msg = b""
```

thì giá trị được ký là:

```text
m = int.from_bytes(sha256(random_8_bytes)[:6], "big")
```

Do chỉ lấy 6 byte đầu nên:

```text
m < 2^48
```

Vì vậy, tuy không biết `m`, ta biết `m` là một nghiệm nhỏ của:

```text
x - s^e ≡ 0 mod q
```

với `q` là một thừa số lớn của `N`.

---

## 5. Recover factor bằng small root

Ta tính:

```python
y = pow(faulty_sig, e, N)
```

Vì:

```text
y ≡ m mod q
```

nên tồn tại nghiệm nhỏ `m < 2^48` sao cho:

```text
x - y ≡ 0 mod q
```

Bài toán này có thể giải bằng Coppersmith/LLL. Trong solver, ta dựng lattice cho đa thức tuyến tính:

```text
f(x) = x - y
```

Sau khi tìm được nghiệm nhỏ `m`, ta lấy:

```python
factor = gcd(N, y - m)
```

Nếu `factor` khác `1` và khác `N`, đó chính là `p` hoặc `q`.

---



Kết quả thu được:

![alt text](image.png)

```text
blockChainPTIT{faulty_rsa_crt_signature_leaks_prime}
```
