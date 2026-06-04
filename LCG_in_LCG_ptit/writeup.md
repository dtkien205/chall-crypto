# Write-up: LCG in LCG

## Thông tin bài

- **Tên bài:** LCG in LCG
- **Thể loại:** Crypto
- **Độ khó đề xuất:** Hard
- **Flag format:** `blockChainPTIT{}`
- **Flag:** `blockChainPTIT{0h_n0_cycl1c_lc6_br34k_my_lc6}`

---

## 1. Lấy dữ liệu từ service

Challenge được deploy bằng Docker service. Khi kết nối bằng `nc`, server trả về bộ dữ liệu cố định:

```bash
nc 127.0.0.1 1337
```

Output gồm:

```text
p = ...
leak = [...]
ct = [...]
```

Trong bài này, `chal.py` chỉ dùng để player đọc source và hiểu cách chương trình mã hóa flag. Không nên chạy trực tiếp `chal.py` để lấy dữ liệu giải, vì nếu chạy demo generator thì `p`, `leak`, `ct` sẽ thay đổi do các giá trị được sinh ngẫu nhiên.

Dữ liệu chính thức để giải bài là bộ `p`, `leak`, `ct` được trả về từ service khi kết nối bằng `nc`.

---

## 2. Phân tích source

Trong `chal.py`, chương trình tạo ra 30 state leak trước:

```python
leak = [c.next() for _ in range(30)]
```

Sau đó dùng các state tiếp theo để tạo keystream mã hóa flag:

```python
ct = [(c.next() & 0xFF) ^ FLAG[i] for i in range(len(FLAG))]
```

Điều này có nghĩa là mỗi byte của flag được XOR với byte thấp của state tiếp theo:

```text
ct[i] = FLAG[i] ^ (next_state & 0xFF)
```

Vì vậy, nếu dự đoán được các state tiếp theo sau 30 giá trị leak, ta có thể khôi phục keystream và XOR ngược để lấy flag.

---

## 3. Cấu trúc LCG

Hàm `next()` có dạng:

```python
def next(self):
    a, b = list_ab[self.curr]
    self.s = (a * self.s + b) % self.m

    self.seed_shuffle = (self.a_shuffle * self.seed_shuffle + self.b_shuffle) % self.p_shuffle
    self.curr = self.seed_shuffle % SIZE
    return self.s
```

State chính `self.s` được cập nhật bằng công thức affine:

```text
s' = a*s + b mod p
```

Tuy nhiên, điểm khó là cặp `(a, b)` không cố định. Chương trình có một danh sách nhiều cặp `(a, b)`:

```python
list_ab = [(random.randint(1,p), random.randint(1,p)) for _ in range(SIZE)]
```

Mỗi lần gọi `next()`, chương trình chọn một cặp `(a, b)` thông qua biến `curr`.

Biến `curr` lại được cập nhật bởi một LCG phụ:

```python
self.seed_shuffle = (self.a_shuffle * self.seed_shuffle + self.b_shuffle) % self.p_shuffle
self.curr = self.seed_shuffle % SIZE
```

Do đó bài này không phải LCG thông thường, mà là một generator có nhiều affine map, trong đó thứ tự chọn map lại bị điều khiển bởi một LCG khác. Đây là lý do bài có tên **LCG in LCG**.

---

## 4. Vì sao không thể giải như LCG thường?

Với LCG cơ bản, ta có:

```text
s_{n+1} = a*s_n + b mod p
```

Nếu biết vài output liên tiếp, ta có thể recover trực tiếp một cặp `(a, b)` duy nhất.

Nhưng trong bài này, công thức thực tế là:

```text
s_{n+1} = a_i*s_n + b_i mod p
```

Trong đó `(a_i, b_i)` có thể thay đổi ở mỗi bước.

Vì vậy, nếu lấy 3 state liên tiếp rồi áp dụng công thức recover LCG thông thường, kết quả sẽ sai. Ta không thể giả định toàn bộ dãy leak được sinh bởi một cặp `(a, b)` duy nhất.

Đây là điểm làm bài khó hơn rõ rệt so với các bài LCG cơ bản.

---

## 5. Ý tưởng chính

Ta quan sát rằng dù `(a, b)` thay đổi, mỗi transition vẫn có dạng affine.

Mỗi transition:

```text
leak[i] -> leak[i+1]
```

có thể xem là một điểm `(x, y)` với:

```text
x = leak[i]
y = leak[i+1]
```

Nếu transition đó dùng affine map `(a, b)`, ta có:

```text
y = a*x + b mod p
```

Nếu hai transition cùng dùng một affine map, ta có hệ:

```text
y1 = a*x1 + b mod p
y2 = a*x2 + b mod p
```

Trừ hai phương trình:

```text
y2 - y1 = a*(x2 - x1) mod p
```

Suy ra:

```text
a = (y2 - y1) * inverse(x2 - x1, p) mod p
b = y1 - a*x1 mod p
```

Như vậy, các transition dùng cùng một map sẽ nằm trên cùng một đường affine modulo `p`.

Ý tưởng giải chính là:

```text
1. Biến các leak liên tiếp thành các transition.
2. Xét từng cặp transition để suy ra ứng viên (a, b).
3. Gom nhóm các transition theo cùng affine map.
4. Lọc ra các affine map thật.
5. Khôi phục sequence map đã được dùng.
6. Tìm chu kỳ của sequence.
7. Dự đoán các state tiếp theo.
8. Lấy byte thấp làm keystream.
9. XOR ngược với ct để lấy flag.
```

---

## 6. Tạo danh sách transition

Từ 30 giá trị leak, ta có 29 transition:

```python
trans = [(leak[i], leak[i + 1]) for i in range(len(leak) - 1)]
```

Mỗi transition có dạng:

```text
(x, y) = (leak[i], leak[i+1])
```

Ta chưa biết transition nào dùng cặp `(a, b)` nào. Tuy nhiên, nếu hai transition cùng dùng một map, chúng sẽ cho ra cùng một cặp `(a, b)` khi tính theo công thức affine.

---

## 7. Recover các affine map ứng viên

Ta duyệt mọi cặp transition.

Giả sử có hai transition:

```text
(x1, y1)
(x2, y2)
```

Nếu chúng cùng dùng một affine map, ta tính được:

```python
dx = (x2 - x1) % p
dy = (y2 - y1) % p

if dx == 0:
    continue

a = dy * pow(dx, -1, p) % p
b = (y1 - a * x1) % p
```

Sau đó lưu lại các transition tạo ra cùng một cặp `(a, b)`:

```python
lines[(a, b)].add(i)
lines[(a, b)].add(j)
```

Ở đây, mỗi `(a, b)` có thể hiểu là một “đường thẳng” trong không gian modulo `p`.

---

## 8. Lọc các affine map thật

Sau khi duyệt mọi cặp transition, ta sẽ thu được rất nhiều ứng viên `(a, b)`.

Tuy nhiên, phần lớn các ứng viên chỉ được tạo ra bởi đúng 2 transition bất kỳ, tức là line ngẫu nhiên. Các affine map thật sẽ xuất hiện nhiều lần hơn vì cùng một map có thể được dùng ở nhiều transition.

Do đó ta lọc:

```python
real = [(ab, sorted(idxs)) for ab, idxs in lines.items() if len(idxs) >= 3]
```

Ý nghĩa:

```text
- Nếu một line chỉ chứa 2 transition, khả năng cao là line ngẫu nhiên.
- Nếu một line chứa từ 3 transition trở lên, khả năng cao đó là affine map thật.
```

Sau đó ta tạo mapping `owner` để biết mỗi transition thuộc affine map nào:

```python
owner = {}

for ab, idxs in real:
    for idx in idxs:
        owner[idx] = ab
```

Nếu giải đúng, tất cả transition đều phải được gán map:

```python
assert len(owner) == len(trans), "Could not group all transitions"
```

---

## 9. Khôi phục sequence map

Sau khi biết mỗi transition thuộc map nào, ta khôi phục sequence các affine map đã được dùng:

```python
seq = [owner[i] for i in range(len(trans))]
```

`seq[i]` là affine map được dùng ở transition thứ `i`.

Ví dụ về mặt ý tưởng:

```text
transition 0 dùng map A
transition 1 dùng map B
transition 2 dùng map C
transition 3 dùng map A
...
```

Ta không cần recover trực tiếp seed của LCG phụ. Chỉ cần biết thứ tự các map đã dùng và tìm được pattern lặp là đủ để predict các state tiếp theo.

---

## 10. Tìm chu kỳ của sequence map

Do `curr` được tạo bởi LCG phụ rồi lấy modulo `SIZE`, sequence map có thể có chu kỳ.

Ta tìm chu kỳ nhỏ nhất `T` sao cho:

```text
seq[i] = seq[i % T]
```

Code:

```python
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
```

Trong instance này, kết quả là:

```text
[+] recovered period: 7
```

Từ đây, ta biết được sau 29 transition đã leak, các transition tiếp theo sẽ tiếp tục dùng affine map theo chu kỳ đã recover.

---

## 11. Dự đoán state tiếp theo

State cuối cùng đã biết là:

```python
state = leak[-1]
```

Đây là state sau 30 lần gọi `next()` đầu tiên.

Tiếp theo, ta cần sinh ra số state bằng với độ dài `ct`, vì mỗi byte của `ct` tương ứng với một state tiếp theo.

Code:

```python
for i in range(len(ct)):
    a, b = pattern[(len(seq) + i) % period]
    state = (a * state + b) % p
    ks.append(state & 0xFF)
```

Giải thích:

```text
- len(seq) là số transition đã biết từ leak.
- Byte đầu tiên của ct dùng transition ngay sau các transition đã biết.
- Ta lấy map tương ứng trong pattern bằng modulo period.
- Sau đó cập nhật state bằng công thức affine.
- Byte thấp state & 0xFF chính là keystream.
```

---

## 12. XOR ngược lấy flag

Vì mã hóa là:

```text
ct[i] = flag[i] ^ keystream[i]
```

nên giải mã là:

```text
flag[i] = ct[i] ^ keystream[i]
```

Code:

```python
flag = bytes(c ^ k for c, k in zip(ct, ks))
print(flag.decode())
```


![alt text](image.png)