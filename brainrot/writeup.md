# Write-up: Brainrot

## Thông tin bài

- **Tên bài:** Brainrot
- **Thể loại:** Crypto
- **Độ khó đề xuất:** Medium-Hard
- **Flag format:** `blockChainPTIT{}`
- **Flag:** `blockChainPTIT{CurS37_aG4i##n_1nDiAneS#s_T0_7h3_Mo0n!!!}`

![alt text](image.png)

---

## 1. Tổng quan bài

Challenge cho ta một file source `chall.sage`.

Với flag format:

```text
blockChainPTIT{...}
```

phần được đem đi mã hóa là:

```text
CurS37_aG4i##n_1nDiAneS#s_T0_7h3_Mo0n!!!
```

Phần này dài 40 ký tự.

Chương trình chia 40 ký tự này thành 10 block, mỗi block 4 ký tự.

Mỗi block sau đó được biến đổi bằng `rot8000`, encode bằng UTF-16, rồi chuyển thành số nguyên để làm hệ số của một đa thức.

---

## 2. Phân tích source

Source chính:

```python
flag = open("flag.txt", "r").read().strip()
assert flag.startswith("blockChainPTIT{") and flag.endswith("}")
flag = flag[len("blockChainPTIT{"):-1]
assert len(flag) == 40
```

---

## 3. Hàm Rot8000

Hàm `rot8000` được định nghĩa như sau:

```python
def rot8000(s):
    news = ''
    for c in s:
        news += chr((ord(c) + 8000))
    return news
```

Nó lấy từng ký tự `c`, rồi thay bằng ký tự Unicode có mã:

```text
ord(c) + 8000
```

Vì:

```text
8000 = 0x1f40
```

nên với một ký tự ASCII, sau khi cộng 8000 rồi encode bằng UTF-16, byte biểu diễn có cấu trúc khá đều.

Ví dụ về mặt ý tưởng:

```text
ASCII char -> char + 0x1f40 -> UTF-16 bytes
```

Đây không phải là mã hóa an toàn, vì phép biến đổi này vẫn giữ cấu trúc tuyến tính theo giá trị ASCII ban đầu.

---

## 4. Flag được biến thành hệ số đa thức

Source tạo danh sách hệ số:

```python
coeffs = [
    b2l(rot8000(flag[i:i+4]).encode('utf-16'))
    for i in range(0, len(flag), 4)
]
```

Vì phần trong flag dài 40 ký tự, mỗi block dài 4 ký tự, nên có:

```text
40 / 4 = 10 hệ số
```

Gọi các hệ số là:

```text
c0, c1, c2, ..., c9
```

Chương trình tạo đa thức:

```python
def poly(x):
    return sum([c*x**i for i,c in enumerate(coeffs)]) % b2l(b'cant_give_you_everything')
```

Tức là:

```text
P(x) = c0 + c1*x + c2*x^2 + ... + c9*x^9 mod m1
```

Trong đó:

```text
m1 = bytes_to_long(b"cant_give_you_everything")
```

---

## 5. Output bị giảm modulo hai lần

Chương trình lấy 3 điểm cố định:

```python
points = [0xdeadbeef, 13371337, 0xcafebabe]
```

Sau đó in:

```python
print([poly(p) % b2l(b'only_half!!!') for p in points])
```

Gọi:

```text
m2 = bytes_to_long(b"only_half!!!")
```

Ta nhận được:

```text
P(x) mod m1 mod m2
```

Nói cách khác, với mỗi điểm `x_i`, tồn tại các số nguyên `k_i` và `t_i` sao cho:

```text
raw_poly(x_i) - k_i*m1 - t_i*m2 = out_i
```

Đây là một phương trình tuyến tính theo các ký tự của flag và các biến phụ `k_i`, `t_i`.

---

## 6. Vì sao bài có thể giải bằng lattice?

Mỗi hệ số `c_i` được sinh từ 4 ký tự flag.

Do UTF-16 của `rot8000` có cấu trúc tuyến tính, mỗi hệ số `c_i` có thể biểu diễn gần đúng dưới dạng:

```text
constant + linear combination of 4 ASCII characters
```

Các ký tự của flag là printable ASCII, nên nếu chọn một giá trị trung tâm, ví dụ:

```text
AVG = 76
```

ta có thể đặt:

```text
char = AVG + small_offset
```

Với flag thật, các `small_offset` không quá lớn.

Ví dụ:

```text
'C' = 67  -> offset = -9
'u' = 117 -> offset = 41
'#' = 35  -> offset = -41
'!' = 33  -> offset = -43
```

Do đó bài toán trở thành:

```text
Tìm nghiệm nhỏ của một hệ phương trình tuyến tính.
```

Đây là dạng bài có thể giải bằng LLL/BKZ.

---

## 7. Dựng biểu thức tuyến tính cho UTF-16

Với mỗi block 4 ký tự, source solve biểu diễn hệ số như sau:

```python
fsym = [
    sum([
        ((fsym[i*4+j] + 76 + 0x40)*256 + 0x1f)
        * (256**2)**(3-j)
        for j in range(4)
    ]) + 0xfffe0000000000000000
    for i in range(10)
]
```

Ý nghĩa:

```text
- fsym[i*4+j] là offset nhỏ của ký tự so với AVG = 76.
- 76 + offset là ASCII thật của ký tự.
- +0x40 và byte 0x1f đến từ việc cộng 8000 = 0x1f40.
- 0xfffe là BOM của UTF-16 little-endian.
```

Nhờ biểu diễn này, toàn bộ đa thức trở thành tuyến tính theo 40 offset ký tự.

---

## 8. Lập hệ phương trình

Với mỗi output, ta tạo một phương trình:

```python
eqs.append(
    sum([fsym[j] * points[i]**j for j in range(10)])
    - ksym[i] * mod2
    - outs[i]
)
```

Sau đó dựng lattice với modulo `mod1`:

```python
A, mons = Sequence(eqs).coefficients_monomials(sparse=False)

L = block_matrix(QQ, [
    [A.T, 1],
    [mod1, 0]
])
```

Ý tưởng là tìm vector trong lattice sao cho phần phương trình bằng 0, còn phần offset ký tự nhỏ.

---

## 9. Scaling để lattice dễ tìm nghiệm

Code dùng ma trận scale:

```python
ws = diagonal_matrix(
    [1]*len(eqs)
    + [44]*len(P.gens()[:-len(outs)])
    + [(mod1//mod2) >> 1]*len(ksym)
    + [1],
    sparse=False
)
```

Ý nghĩa:

```text
- 3 cột đầu là phần equation.
- 40 cột tiếp theo là offset ký tự, được bound khoảng 44.
- 3 cột tiếp theo là biến phụ do modulo m2.
- Cột cuối là constant.
```

Sau đó chạy BKZ:

```python
L /= ws
L = L.BKZ(block_size=40, proof=False)
L *= ws
```

Nếu thành công, ta tìm được một vector có dạng:

```text
0, 0, 0, offset_0, offset_1, ..., offset_39, k0, k1, k2, ±1
```

Khi cộng lại với `AVG = 76`, ta thu được các ký tự thật của flag.

---