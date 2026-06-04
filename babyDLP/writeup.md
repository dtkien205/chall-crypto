# Write-up: babyDLP

## Thông tin bài

- **Tên bài:** babyDLP
- **Thể loại:** Crypto
- **Độ khó đề xuất:** Hard
- **Flag format:** `blockChainPTIT{}`
- **Flag:** `blockChainPTIT{dlp_and_bkz_with_big_blocksize_together}`

---

## 1. Tổng quan bài

Challenge cung cấp một dịch vụ chữ ký số chạy trên elliptic curve.

Khi kết nối tới service, server in ra public key:

```text
Q = d * G
```

Trong đó:

```text
d = bytes_to_long(flag)
```

Sau đó server cho phép người chơi ký message tùy ý.

Mục tiêu của bài là khôi phục `d`, từ đó khôi phục lại flag.

---

## 2. Phân tích source

Phần quan trọng nhất của source nằm trong hàm `sign()`:

```python
def sign(msg, d):
    h = int(sha256(msg).hexdigest(), 16)

    k1 = crc32(msg + str(randint(1, 2**32)).encode())
    k2 = crc32(msg + str(randint(1, 2**32)).encode())

    R = (k1 + k2) * G
    s = (h * k2 + d * R[0]) / k1

    return R, s
```

Ở đây, mỗi chữ ký trả về hai giá trị:

```text
R
s
```

Công thức chữ ký là:

```text
R = (k1 + k2) * G
```

và:

```text
s = (h * k2 + d * R.x) / k1
```

Trong đó:

```text
h = SHA256(msg)
d = private key
R.x = tọa độ x của điểm R
k1, k2 = nonce bí mật
```

Điểm yếu nằm ở cách sinh `k1` và `k2`.

Chúng được tạo bằng `crc32()`, nên mỗi nonce chỉ có kích thước tối đa 32 bit.

---

## 3. Vì sao CRC32 làm nonce là nguy hiểm?

Trong các hệ chữ ký số, nonce phải đủ lớn và không thể đoán được.

Nếu nonce bị lộ, bị reuse, hoặc quá nhỏ, private key có thể bị khôi phục.

Trong bài này:

```python
k1 = crc32(...)
k2 = crc32(...)
```

Nghĩa là:

```text
0 <= k1 < 2^32
0 <= k2 < 2^32
```

So với kích thước của trường elliptic curve, 32 bit là rất nhỏ.

Vì vậy, tuy ta không biết trực tiếp `k1` và `k2`, ta biết chắc rằng chúng là các unknown nhỏ.

Đây là dạng bài có thể đưa về lattice và giải bằng LLL/BKZ.

---

## 4. Lập phương trình từ chữ ký

Từ công thức:

```text
s = (h * k2 + d * R.x) / k1
```

Ta nhân hai vế với `k1`:

```text
s * k1 = h * k2 + d * R.x
```

Chuyển vế:

```text
s * k1 - h * k2 - d * R.x = 0 mod p
```

Với mỗi chữ ký, ta thu được một phương trình tuyến tính theo các ẩn:

```text
d
k1
k2
```

Trong đó:

```text
d  là private key cần tìm
k1 là nonce nhỏ 32 bit
k2 là nonce nhỏ 32 bit
```

Nếu ta xin nhiều chữ ký, ta có hệ:

```text
s0 * k0_1 - h0 * k0_2 - d * r0 = 0 mod p
s1 * k1_1 - h1 * k1_2 - d * r1 = 0 mod p
s2 * k2_1 - h2 * k2_2 - d * r2 = 0 mod p
...
```

Trong đó:

```text
ri = R_i.x
```

---

## 5. Vì sao cần nhiều chữ ký?

Một chữ ký có quá ít thông tin để tìm `d`.

Nhưng với nhiều chữ ký, `d` xuất hiện chung trong tất cả các phương trình, còn mỗi chữ ký có cặp nonce riêng:

```text
signature 0: d, k0_1, k0_2
signature 1: d, k1_1, k1_2
signature 2: d, k2_1, k2_2
...
```

Ta biết rằng tất cả các `k` đều nhỏ hơn `2^32`.

Vì vậy, bài toán trở thành:

```text
Tìm nghiệm nguyên nhỏ của một hệ phương trình tuyến tính modulo p.
```

Đây là dạng rất phù hợp để giải bằng lattice reduction.

---

## 6. Recover private key `d` bằng BKZ

Ta tạo các phương trình:

```python
eqs.append(ss[i] * ks[i * 2] - hs[i] * ks[i * 2 + 1] - d_sym * rs[i])
```

Sau đó lấy ma trận hệ số:

```python
A, mons = Sequence(eqs).coefficients_monomials(sparse=False)
```

Rồi dựng lattice:

```python
L = block_matrix(QQ, [
    [A.T, 1],
    [p, 0]
])
```

Mục tiêu của lattice là tìm một vector thỏa mãn hệ phương trình modulo `p`, đồng thời có các thành phần nonce nhỏ.

Ta scale các cột để giúp BKZ ưu tiên nghiệm có dạng mong muốn:

```python
ws = diagonal_matrix(
    [1] * len(eqs) + [p] + [1 << 32] * 2 * len(eqs),
    sparse=False
)
```

Ý nghĩa scale:

```text
- Phần equation được giữ nhỏ.
- Private key d có kích thước khoảng p.
- Các nonce k1, k2 được giới hạn khoảng 2^32.
```

Sau đó chạy BKZ:

```python
L /= ws
L = L.BKZ(blocksize=40, proof=False)
L *= ws
```

Khi lattice reduction thành công, ta tìm được một dòng có dạng:

```text
0, 0, ..., 0, d, k0_1, k0_2, k1_1, k1_2, ...
```

Trong đó các `k` đều có bit length không quá 32 bit.

Code lọc nghiệm:

```python
for row in L:
    if row[:len(eqs)] == 0:
        if all([x < 0 for x in row[len(eqs):]]):
            row *= -1

        row = row.change_ring(ZZ)

        if row[len(eqs)].bit_length() > 150 and all(
            [32 >= x.bit_length() > 1 for x in row[len(eqs) + 1:]]
        ):
            print(row)
            break

d = row[len(eqs)]
```

Sau bước này, ta recover được:

```text
d = bytes_to_long(flag) mod p
```

---

## 7. Vì sao recover `d` chưa đủ để lấy flag trực tiếp?

Trong source:

```python
d = bytes_to_long(flag.encode())
Q = d * G
```

Tuy nhiên elliptic curve hoạt động modulo `p`.

Vì vậy khi recover từ phương trình chữ ký, thực chất ta lấy được giá trị của flag theo modulo `p`:

```text
d ≡ bytes_to_long(flag) mod p
```

Với flag:

```text
blockChainPTIT{dlp_and_bkz_with_big_blocksize_together}
```

độ dài flag là 55 byte, tức khoảng:

```text
55 * 8 = 440 bit
```

Trong khi modulus `p` của curve chỉ khoảng 195 bit.

Do đó không thể lấy trực tiếp:

```python
long_to_bytes(d)
```

vì `d` chỉ là phần dư modulo `p`.

Ta cần khôi phục số nguyên ban đầu:

```text
flag_int = d + k * p
```

với một số nguyên `k` nào đó.

---

## 8. Dùng format flag để khôi phục flag

Ta biết flag có format:

```text
blockChainPTIT{...}
```

và các ký tự bên trong chủ yếu là:

```text
a-z
_
```

Do đó ta biểu diễn flag dưới dạng tổng theo cơ số 256:

```text
c0 * 256^54 + c1 * 256^53 + ... + c49 * 256 + c54
```

Mỗi `ci` là mã ASCII của một ký tự trong flag.

Vì biết prefix và suffix:

```text
prefix = blockChainPTIT{
suffix = }
```

ta có thể trừ phần đã biết khỏi phương trình, chỉ để lại các ký tự chưa biết bên trong flag.

Phương trình có dạng:

```text
unknown_part = m + k * p
```

Trong đó:

```text
m = phần dư sau khi trừ prefix và suffix
k = số nguyên chưa biết
```

---

## 9. Trick đưa ký tự về unknown nhỏ

Các ký tự bên trong flag thuộc nhóm lowercase và `_`.

Mã ASCII của lowercase nằm quanh khoảng:

```text
a = 97
z = 122
_ = 95
```

Giá trị trung bình có thể chọn là:

```text
AVG_VALUE = 106
```

Thay vì giải trực tiếp các ký tự ASCII, ta đặt:

```text
ci = xi + 106
```

Khi đó:

```text
xi = ci - 106
```

Các `xi` sẽ rất nhỏ, thường nằm trong khoảng khoảng ±15.

Điều này giúp lattice hoạt động tốt hơn rất nhiều.

---

## 10. Brute-force thêm một ký tự để giảm độ khó

Vì flag dài 55 byte, phần unknown dài 39 ký tự.

Nếu đưa toàn bộ 39 ký tự vào lattice cùng lúc, bài toán khá nặng.

Ta có thể brute-force ký tự đầu tiên bên trong dấu `{}`:

```python
for c in 'abcdefghijklmnopqrstuvwxyz_':
    known_format = 'blockChainPTIT{' + c
```

Việc đoán trước 1 ký tự giúp giảm số unknown và làm BKZ ổn định hơn.

Sau đó lattice chỉ cần tìm các ký tự còn lại.

---

![alt text](image.png)

```text
blockChainPTIT{dlp_and_bkz_with_big_blocksize_together}
```

---