# Write-up: Matrix

## Thông tin bài

- **Tên bài:** Matrix
- **Thể loại:** Crypto
- **Độ khó đề xuất:** Hard
- **Flag format:** `blockChainPTIT{}`
- **Flag:** `blockChainPTIT{7c6684ff4a69f86fb16374051e7b2db6c0497f02e1f2d49b7cdb005873941541}`

---

## 1. Lấy dữ liệu từ đề

Challenge cung cấp source Sage và một số dữ liệu leak.

Các dữ liệu quan trọng gồm:

```text
p = 61996545789950044511807056126248141945304434838920379595334089328489467238193

hints = [
    60063441005095171597098858010795632629468865189663817083811738261468640425838*z2
    + 18190931364402322785572512418893267163264663934344191594397727140941016963494,

    1933104784854872914708198115452509315835569649256562511522351067020826812355*z2
    + 22576394155028824954295303146749596176130404633621215135608577696849350286187
]

C0 = 504431219805193233494638855346643150...
C1 = 437561477922777662981107858757923689...
```

Trong đó:

- `p` là một số nguyên tố 256-bit.
- `hints` là hai eigenvalue của ma trận sau khi bị lũy thừa.
- `C0`, `C1` là prefix thập phân của hai phần tử trong ma trận kết quả.

Mục tiêu là khôi phục lại secret 64 byte bên trong flag:

```text
blockChainPTIT{secret}
```

---

## 2. Phân tích source

Trong source, secret có độ dài 64 byte và được chia thành 4 block, mỗi block 16 byte:

```python
a = bytes_to_long(secret[0:16])
b = bytes_to_long(secret[16:32])
c = bytes_to_long(secret[32:48])
d = bytes_to_long(secret[48:64])
```

Sau đó chương trình tạo ma trận:

```text
M = [a b]
    [c d]
```

Tức là:

```text
M = [[a, b],
     [c, d]]
```

với các phần tử thuộc trường hữu hạn `GF(p)`.

Sau đó chương trình tính:

```python
C = M
for _ in range(31337):
    C = C^1337
```

Điều này tương đương với:

```text
C = M^(1337^31337)
```

Đặt:

```text
E = 1337^31337
```

Ta có:

```text
C = M^E
```

---

## 3. Những dữ liệu bị leak

Đề không leak trực tiếp ma trận `M`, mà leak một phần thông tin về ma trận `C`.

Cụ thể:

```text
hints = eigenvalues của C trong GF(p^2)
C0 = prefix decimal của C[0][0]
C1 = prefix decimal của C[0][1]
```

Nghĩa là ta biết:

```text
C[0][0] bắt đầu bằng 504431219805193233494638855346643150
C[0][1] bắt đầu bằng 437561477922777662981107858757923689
```

Nhưng ta không biết toàn bộ giá trị chính xác của `C[0][0]` và `C[0][1]`.

---

## 4. Ý tưởng chính

Ta cần khôi phục ma trận ban đầu:

```text
M = [a b]
    [c d]
```

Nếu khôi phục được `a, b, c, d`, ta sẽ có lại secret:

```python
secret = long_to_bytes(a, 16) + long_to_bytes(b, 16) + long_to_bytes(c, 16) + long_to_bytes(d, 16)
```

Sau đó ghép với format flag:

```python
flag = b"blockChainPTIT{" + secret + b"}"
```

Ý tưởng giải gồm các phần chính:

```text
1. Làm việc với eigenvalue trong GF(p^2).
2. Từ eigenvalue của C, khôi phục candidate eigenvalue của M.
3. Vì gcd(E, p^2 - 1) = 1337 nên có 1337 candidate.
4. Dùng điều kiện trace để lọc ra candidate đúng.
5. Dùng Cayley-Hamilton để viết C = uM + vI.
6. Từ prefix của C[0][0], C[0][1], recover a và b bằng modular interval + lattice 2D.
7. Tính d từ trace.
8. Tính c từ determinant.
9. Ghép lại secret và lấy flag.
```

---

## 5. Quan hệ giữa eigenvalue của M và C

Gọi eigenvalue của `M` là:

```text
lambda và lambda^p
```

Vì `C = M^E`, eigenvalue của `C` sẽ là:

```text
mu = lambda^E
mu_bar = (lambda^p)^E
```

Đề leak hai eigenvalue này dưới dạng phần tử trong `GF(p^2)`.

Ta có:

```text
E = 1337^31337
```

Và:

```text
gcd(E, p^2 - 1) = 1337
```

Điều này có nghĩa là khi lấy căn bậc `E` trong nhóm nhân `GF(p^2)*`, mỗi eigenvalue của `C` có thể có `1337` preimage.

Nói cách khác, từ `mu` ta không thu được duy nhất một `lambda`, mà thu được 1337 ứng viên.

---

## 6. Dựng trường GF(p^2)

Trong Sage, `z2` là generator của extension bậc 2. Khi chuyển sang Python thuần, ta biểu diễn phần tử trong `GF(p^2)` dưới dạng:

```text
a*z + b
```

với quan hệ:

```text
z^2 - TRACE_Z*z + NORM_Z = 0
```

Trong solve script, ta dùng class `Fp2` để tự cài đặt cộng, trừ, nhân, lũy thừa, nghịch đảo và liên hợp.

```python
class Fp2:
    def __init__(self, a=0, b=0):
        self.a = a % p
        self.b = b % p
```

Hai eigenvalue leak được biểu diễn là:

```python
mu = Fp2(A, C)
mu_bar = Fp2(B, D)
```

---

## 7. Recover các candidate eigenvalue của M

Ta cần tìm `lambda` sao cho:

```text
lambda^E = mu
```

Vì:

```text
gcd(E, p^2 - 1) = 1337
```

nên ta xử lý theo nhóm nhân có order:

```text
order = p^2 - 1
```

Script tính một nghiệm ban đầu `lam0`, sau đó nhân với các căn bậc 1337 của unity để sinh đủ 1337 candidate:

```python
omega = pow(5, (p - 1) // 1337, p)
zeta = 1

for k in range(1337):
    lam = lam0 * Fp2(0, zeta)
    ...
    zeta = (zeta * omega) % p
```

Mỗi `lam` là một ứng viên eigenvalue của ma trận `M`.

---

## 8. Lọc candidate bằng trace

Với ma trận:

```text
M = [a b]
    [c d]
```

Trace của ma trận là:

```text
tr(M) = a + d
```

Mặt khác, tổng hai eigenvalue cũng chính là trace:

```text
tr(M) = lambda + lambda^p
```

Do `a` và `d` đều là số được tạo từ 16 byte printable ASCII, nên `a + d` phải là tổng của hai số 16-byte printable.

Đây là điều kiện lọc rất mạnh.

Script kiểm tra điều này bằng hàm:

```python
def possible_sum16(t):
    ...
```

Trong 1337 candidate, chỉ có một candidate thỏa mãn điều kiện trace:

```python
assert len(trace_candidates) == 1
```

Sau bước này, ta thu được:

```text
trace của M
determinant của M
```

---

## 9. Dùng Cayley-Hamilton để liên hệ C và M

Vì `C = M^E`, theo định lý Cayley-Hamilton, mọi lũy thừa của ma trận 2x2 đều có thể viết dưới dạng tuyến tính theo `M` và ma trận đơn vị `I`.

Do đó tồn tại `u, v` sao cho:

```text
C = uM + vI
```

Từ đó:

```text
C[0][1] = u*b
```

và:

```text
C[0][0] = u*a + v
```

Đây là điểm quan trọng giúp recover `a` và `b`.

Sau khi biết eigenvalue đúng, ta tính được `u` và `v` bằng interpolation trên eigenvalue:

```python
u = (mu - mu_bar) * (lam - lam.conj()).inv()
v = mu - u * lam
```

Kết quả `u` và `v` thuộc `GF(p)`.

---

## 10. Recover a và b từ prefix decimal

Ta chỉ biết prefix của:

```text
C[0][0] = u*a + v mod p
C[0][1] = u*b mod p
```

Cụ thể:

```text
str(C[0][0]).startswith(P0)
str(C[0][1]).startswith(P1)
```

Trong đó:

```python
P0 = "504431219805193233494638855346643150"
P1 = "437561477922777662981107858757923689"
```

Vì `a` và `b` là 16 byte printable ASCII, ta biết chúng nằm trong khoảng:

```text
int.from_bytes(b" " * 16, "big") <= x <= int.from_bytes(b"~" * 16, "big")
```

Bài toán trở thành:

```text
Tìm x printable 16 byte sao cho:
prefix interval chứa u*x + shift mod p
```

Với:

```text
x = a, shift = v
x = b, shift = 0
```

Đây là bài toán modular interval. Ta dùng lattice 2D / Gauss reduction để tìm `x` thỏa điều kiện.

Trong script, phần này được xử lý bởi:

```python
solve_mod_interval(...)
candidates_from_prefix(...)
```

Kết quả:

```python
acands = candidates_from_prefix(P0, u, v)
bcands = candidates_from_prefix(P1, u, 0)

assert len(acands) == 1
assert len(bcands) == 1
```

Từ đó recover được `a` và `b`.

---

## 11. Recover c và d

Sau khi có `a`, `b`, trace và determinant, ta recover `d` rất đơn giản:

```text
d = trace - a
```

Vì:

```text
trace = a + d
```

Tiếp theo, determinant của ma trận là:

```text
det(M) = ad - bc
```

Suy ra:

```text
c = (ad - det(M)) * b^(-1) mod p
```

Code:

```python
d = trM - a
c = ((a*d - detM) % p) * pow(b, -1, p) % p
```

Sau đó kiểm tra cả 4 block đều là 16 byte printable:

```python
assert printable16(a)
assert printable16(b)
assert printable16(c)
assert printable16(d)
```

---

## 12. Ghép secret và flag

Khi đã có đủ `a, b, c, d`, ta chuyển từng số về 16 byte:

```python
secret = as16(a) + as16(b) + as16(c) + as16(d)
```

Sau đó ghép với flag format mới:

```python
flag = b"blockChainPTIT{" + secret + b"}"
```

Kết quả:

![alt text](image.png)

```text
blockChainPTIT{7c6684ff4a69f86fb16374051e7b2db6c0497f02e1f2d49b7cdb005873941541}
```

---
