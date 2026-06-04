# Write-up: Pseud0 Random Generator

## Thông tin bài

- **Tên bài:** Pseud0 Random Generator
- **Thể loại:** Crypto
- **Độ khó đề xuất:** Medium
- **Flag format:** `blockChainPTIT{}`
- **Flag:** `blockChainPTIT{Pseud0_R4nd0m_G3ner4t0r_1s_n0t_th4t_h4rd}`

---

## 1. Lấy dữ liệu từ service

Challenge được deploy bằng Docker service. Khi kết nối bằng `nc`, server trả về một bộ dữ liệu cố định:

```bash
nc 127.0.0.1 1337
```

Output gồm:

```text
enc = ...
a = ...
c = ...
m = ...
lcg.next() = ...
hex_ct = ...
```

Trong bài này, `part1.py` và `part2.py` chỉ dùng để player đọc source và hiểu cách chương trình mã hóa dữ liệu.  
Không nên chạy trực tiếp source để lấy dữ liệu giải, vì phần sinh tham số trong `part1.py` có sử dụng random.

Dữ liệu chính thức để giải bài là bộ instance được trả về từ service.

---

## 2. Phân tích Part 1

Trong `part1.py`, chương trình tạo seed ngẫu nhiên 50-bit:

```python
seed = getRandomInteger(50)
```

Sau đó tạo key AES bằng:

```python
key = sha256(long_to_bytes(seed)).digest()
```

Plaintext phần 1 được mã hóa bằng AES-ECB:

```python
enc = AES.new(key, AES.MODE_ECB).encrypt(pad(part_1, 16))
```

Vấn đề là ta không biết `seed`.  
Tuy nhiên chương trình leak một output của LCG:

```python
print(f"{lcg.next() = }")
```

Hàm `next()` có dạng:

```python
self.seed = (self.a * self.seed ** 65537 + self.c) % m
return self.seed >> 20
```

Nghĩa là nếu gọi state mới là `S1`, ta biết:

```text
t = S1 >> 20
```

Nhưng 20 bit thấp của `S1` bị mất.

---

## 3. Recover seed từ output bị truncate

Ta có:

```text
S1 = a * seed^65537 + c mod m
```

Service leak:

```text
t = S1 >> 20
```

Do đó:

```text
S1 = (t << 20) + r
```

với:

```text
0 <= r < 2^20
```

Ta brute force `r`. Với instance cố định này, solve script duyệt từ trên xuống để tìm nghiệm nhanh hơn.

Với mỗi ứng viên `S1`, ta chuyển vế:

```text
S1 - c = a * seed^65537 mod m
```

Suy ra:

```text
X = a^(-1) * (S1 - c) mod m
```

Khi đó:

```text
X = seed^65537 mod m
```

Vì `m` là prime và trong instance này `65537` khả nghịch modulo `m - 1`, ta tính:

```python
einv = inverse(65537, m - 1)
seed = pow(X, einv, m)
```

Sau đó kiểm tra:

```python
seed < 2^50
```

và verify lại công thức LCG.

---

## 4. Giải mã Part 1

Sau khi recover được seed, ta dựng lại AES key:

```python
key = sha256(long_to_bytes(seed)).digest()
```

Rồi decrypt ciphertext:

```python
pt1 = unpad(AES.new(key, AES.MODE_ECB).decrypt(enc), 16)
```

Kết quả phần 1:

```text
blockChainPTIT{Pseud0_R4nd0m_G3ner4t0r
```

---

## 5. Phân tích Part 2

Trong `part2.py`, chương trình xử lý từng byte của phần 2.

Trước tiên, nếu không phải byte đầu tiên, nó XOR byte hiện tại với byte trước đó:

```python
if i > 0:
    flag[i] ^= flag[i-1]
```

Sau đó byte được đưa qua hàm biến đổi:

```python
v ^= v >> 4
v ^= v >> 3
v ^= v >> 2
v ^= v >> 1
```

Output cuối cùng được in dưới dạng hex:

```text
hex_ct = 6768107b1a357132741539783d6a661b5f3b
```

---

## 6. Đảo ngược hàm biến đổi byte

Vì đầu vào chỉ là 1 byte, ta có thể xây bảng nghịch đảo bằng cách brute force toàn bộ giá trị từ `0` đến `255`.

```python
inv = [0] * 256

for b in range(256):
    inv[g(b)] = b
```

Khi đó, với mỗi byte ciphertext `yi`, ta có thể lấy lại giá trị trước khi qua hàm `g`:

```python
zi = inv[yi]
```

---

## 7. Đảo XOR dây chuyền

Do encryption xử lý in-place, byte thứ `i` trước khi qua hàm `g` là:

```text
zi = plaintext[i] XOR ciphertext[i-1]
```

với `i > 0`.

Vì vậy khi decrypt:

```python
x[0] = inv[y[0]]
x[i] = inv[y[i]] ^ y[i-1]
```

Từ đó recover được phần 2:

```text
_1s_n0t_th4t_h4rd}
```

## 8. Flag

![alt text](image.png)

```text
blockChainPTIT{Pseud0_R4nd0m_G3ner4t0r_1s_n0t_th4t_h4rd}
```


