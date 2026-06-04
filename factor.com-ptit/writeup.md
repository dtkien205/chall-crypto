# Write-up: factor.com

## Thông tin bài

- **Tên bài:** factor.com
- **Thể loại:** Crypto
- **Độ khó đề xuất:** Medium
- **Flag format:** `blockChainPTIT{}`
- **Flag:** `blockChainPTIT{many_small_primes_make_rsa_fragile}`

---

## 1. Tổng quan bài

Challenge cung cấp một dịch vụ mã hóa RSA.

Mỗi lần người chơi kết nối hoặc yêu cầu mã hóa mới, server sinh ra ba giá trị:

```text
N
e
c
```

Trong đó `c` là ciphertext của flag.

Mục tiêu của bài là khai thác cấu trúc yếu của modulus `N`, khôi phục lại plaintext và lấy flag.

---

## 2. Phân tích source

Phần quan trọng nhất của source nằm trong hàm `encrypt_flag()`:

```python
def encrypt_flag():
    N = 1
    while N.bit_length() < 2048:
        N *= getPrime(random.randint(2,512))
    e = getPrime(random.randint(1024,2048))
    c = pow(bytes_to_long(flag), e, N)
    return N, e, c
```

Ở đây, server không tạo RSA modulus theo dạng thông thường:

```text
N = p * q
```

Thay vào đó, server nhân rất nhiều số nguyên tố lại với nhau cho tới khi `N` đạt kích thước khoảng 2048 bit.

Ngoài ra, kích thước của mỗi prime factor được chọn ngẫu nhiên trong khoảng:

```text
2 bit đến 512 bit
```

Điểm yếu nằm ở việc một số prime factor của `N` có thể rất nhỏ.

---

## 3. Vì sao nhiều prime nhỏ là nguy hiểm?

Trong RSA, độ an toàn phụ thuộc rất nhiều vào việc không thể phân tích `N` ra thừa số nguyên tố.

Nếu `N` có dạng chuẩn:

```text
N = p * q
```

với `p`, `q` đều lớn, việc factor `N` là khó.

Nhưng trong bài này, `N` được tạo bằng cách nhân nhiều prime có kích thước ngẫu nhiên. Do đó có khả năng xuất hiện các prime rất nhỏ như:

```text
2-bit, 10-bit, 20-bit, ...
```

Nếu ta tìm được một prime factor nhỏ `q` sao cho:

```text
q | N
```

thì ta có thể giảm bài toán RSA modulo `q` và lấy được một phần thông tin về flag.

---

## 4. Lập phương trình từ RSA

Server mã hóa flag theo công thức:

```text
c = flag^e mod N
```

Giả sử ta tìm được một ước nhỏ `q` của `N`.

Vì `q` chia hết `N`, ta có thể xét phương trình trên modulo `q`:

```text
c mod q = flag^e mod q
```

Nói cách khác, thay vì cần giải trực tiếp trên modulus rất lớn `N`, ta chỉ cần giải bài toán nhỏ hơn trên modulus `q`.

---

## 5. Recover `flag mod q`

Với mỗi prime factor nhỏ `q`, ta có:

```text
flag^e ≡ c mod q
```

Do `q` nhỏ, ta có thể làm việc trong vành:

```python
Zmod(q)
```

Sau đó lấy căn bậc `e`:

```python
m = Zmod(q)(c).nth_root(e)
```

Khi đó ta thu được:

```text
flag ≡ m mod q
```

Như vậy, mỗi prime factor nhỏ cho ta một phương trình đồng dư của flag.

---

## 6. Thu thập nhiều phương trình đồng dư

Một giá trị `flag mod q` là chưa đủ để khôi phục toàn bộ flag.

Tuy nhiên server cho phép người chơi yêu cầu nhiều lần mã hóa mới.

Mỗi lần server sinh một `N` mới. Nếu ta tiếp tục tìm các prime factor nhỏ trong các giá trị `N` khác nhau, ta sẽ thu được nhiều phương trình:

```text
flag ≡ m1 mod q1
flag ≡ m2 mod q2
flag ≡ m3 mod q3
...
```

Khi tích hoặc `lcm` của các modulus đủ lớn, ta có thể ghép các phương trình này lại để khôi phục flag.

---

## 7. Tìm prime factor nhỏ bằng `gcd`

Thay vì factor toàn bộ `N`, ta chỉ cần thử lấy các thừa số nhỏ.

Ta tạo một số `cof` là tích của nhiều prime nhỏ:

```python
cof = prod(primes(10**8))
```

Sau đó tính:

```python
small_part = gcd(N, cof)
```

Nếu:

```text
small_part > 1
```

thì `small_part` chứa các prime factor nhỏ của `N`.

Đây là cách nhanh hơn rất nhiều so với việc factor toàn bộ modulus 2048 bit.

---

## 8. Ghép nghiệm bằng CRT

Sau khi thu được nhiều cặp:

```text
mi = flag mod qi
```

Ta dùng Chinese Remainder Theorem:

```python
flag_int = crt(vals, mods)
```

Kết quả là một số nguyên thỏa mãn tất cả các phương trình đồng dư đã thu thập.

Khi modulus tổng đủ lớn hơn giá trị thật của flag, kết quả CRT chính là:

```text
bytes_to_long(flag)
```

Cuối cùng, đổi số nguyên về bytes:

```python
long_to_bytes(flag_int)
```

---

## 9. Script khai thác

Ý tưởng chính của script là:

```text
1. Kết nối tới server.
2. Đọc N, e, c.
3. Tính gcd(N, cof) để lấy phần thừa số nhỏ.
4. Recover flag mod small_part bằng nth_root().
5. Lưu lại modulus và residue.
6. Lặp lại cho tới khi lcm(mods) đủ lớn.
7. Dùng CRT để dựng lại flag.
```

Phần xử lý chính:

```python
small_part = gcd(N, cof)

if small_part > 1:
    m = Zmod(small_part)(c).nth_root(e)
    mods.append(small_part)
    vals.append(ZZ(m))

flag_int = crt(vals, mods)
print(long_to_bytes(int(flag_int)))
```

Kết quả thu được:

![alt text](image.png)

```text
blockChainPTIT{many_small_primes_make_rsa_fragile}
```
