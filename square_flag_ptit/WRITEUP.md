# More Data, More System - Writeup

## 1. Phân tích đề bài

Source chính của challenge là `chall.py`. Chương trình đọc flag từ `flag.txt`, kiểm tra flag dài `64` byte và có format `blockChainPTIT{...}`.

```python
from M import M

flag = open("flag.txt", "r").read().strip().encode()

n = 64
assert len(flag) == n and flag[:15] == b"blockChainPTIT{" and flag[-1:] == b"}"
mod = 0x10001
```

Sau đó, chương trình nhân ma trận `M` với vector byte của flag:

```python
for i in range(n):
    dot = 0
    for j in range(n):
        dot += M[i][j] * flag[j]
    result.append(dot % mod)
```

Nói cách khác, ta có hệ phương trình:

```text
M * flag ≡ result (mod 65537)
```

Trong đó:

- `M` là ma trận `64 x 64`.
- `flag` là vector gồm 64 giá trị ASCII.
- `result` là vector kết quả đã cho.
- `mod = 0x10001 = 65537`.

---

## 2. Nhận xét quan trọng

`65537` là một số nguyên tố. Vì vậy ta có thể giải hệ phương trình tuyến tính trong trường hữu hạn modulo `65537` bằng khử Gauss-Jordan.

Nếu ma trận `M` khả nghịch, ta có thể tính trực tiếp:

```text
flag = M^(-1) * result mod 65537
```

Tuy nhiên khi kiểm tra rank, ma trận `M` chỉ có rank `60`, tức là thiếu `4` điều kiện để xác định nghiệm duy nhất.

May mắn là đề bài cho biết format flag:

```text
blockChainPTIT{...}
```

Ta biết chắc các byte đầu và byte cuối của flag:

```text
flag[0:15] = b"blockChainPTIT{"
flag[63]   = b"}"
```

Các điều kiện này có thể được thêm vào hệ phương trình để khôi phục nghiệm duy nhất.

---

## 3. Lập hệ phương trình

Đầu tiên, ta đưa mỗi dòng của ma trận `M` vào augmented matrix cùng với `result[i]`.

```python
A = []
for i in range(n):
    row = [int(M[i][j]) % mod for j in range(n)]
    row.append(result[i] % mod)
    A.append(row)
```

Sau đó thêm các phương trình tương ứng với format flag.

Ví dụ, nếu biết `flag[0] = ord('b')`, ta thêm một dòng:

```text
1 * flag[0] = ord('b')
```

Code:

```python
prefix = b"blockChainPTIT{"
for idx, value in enumerate(prefix):
    row = [0] * n
    row[idx] = 1
    row.append(value)
    A.append(row)

row = [0] * n
row[-1] = 1
row.append(ord("}"))
A.append(row)
```

---

## 4. Giải hệ bằng Gauss-Jordan modulo 65537

Ở số thực, phép khử Gauss thường dùng phép chia. Nhưng trong modulo, phép chia cho `a` được thay bằng nhân với nghịch đảo modular của `a`.

Trong Python, nghịch đảo modular được tính bằng:

```python
pow(a, -1, mod)
```

Code khử Gauss-Jordan:

```python
rows = len(A)
cols = n
r = 0
pivot_cols = []

for c in range(cols):
    pivot = None
    for i in range(r, rows):
        if A[i][c] % mod != 0:
            pivot = i
            break

    if pivot is None:
        continue

    A[r], A[pivot] = A[pivot], A[r]

    inv = pow(A[r][c], -1, mod)
    A[r] = [(x * inv) % mod for x in A[r]]

    for i in range(rows):
        if i != r and A[i][c] % mod != 0:
            factor = A[i][c] % mod
            A[i] = [
                (A[i][j] - factor * A[r][j]) % mod
                for j in range(cols + 1)
            ]

    pivot_cols.append(c)
    r += 1
```

---

## 5. Khôi phục flag

Sau khi đưa hệ về dạng rút gọn, ta lấy nghiệm ở cột cuối của augmented matrix.

```python
flag_nums = [0] * n
for i, c in enumerate(pivot_cols):
    flag_nums[c] = A[i][-1] % mod

flag = bytes(flag_nums).decode()
print(flag)
```

---

## 6. Kết quả

Chạy script ta thu được:

```text
blockChainPTIT{s0lv3_l1n34r_syst3m_m0d_65537_w1th_kn0wn_f0rm4t5}
```

## Flag

![alt text](image.png)

```text
blockChainPTIT{s0lv3_l1n34r_syst3m_m0d_65537_w1th_kn0wn_f0rm4t5}
```

---

## 7. Kết luận

Challenge này là một bài crypto tuyến tính. Điểm chính là nhận ra output không phải mã hóa phức tạp, mà là kết quả của phép nhân ma trận modulo một số nguyên tố.

Hướng giải đúng:

1. Đọc source và nhận ra `result = M * flag mod 65537`.
2. Xem từng byte flag là một ẩn số.
3. Lập hệ phương trình tuyến tính modulo `65537`.
4. Dùng format `blockChainPTIT{...}` để bổ sung điều kiện đã biết.
5. Khử Gauss-Jordan modulo để tìm nghiệm.
6. Chuyển các số thu được về ASCII để lấy flag.
