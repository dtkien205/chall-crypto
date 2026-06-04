# Matrix

- **Category:** Crypto
- **Difficulty:** Hard
- **Flag format:** `blockChainPTIT{...}`

## Ý tưởng triển khai

`chall.sage` là source chính của challenge. File này cho player biết cách flag được xử lý và cách dữ liệu leak được tạo ra.

Trong bài này, phần secret bên trong flag có độ dài 64 byte. Secret được chia thành 4 block, mỗi block 16 byte:

```text
a, b, c, d
```

Sau đó 4 block này được chuyển thành số nguyên và đưa vào ma trận 2x2 trên trường hữu hạn `GF(p)`:

```text
M = [a b]
    [c d]
```

Chương trình không leak trực tiếp ma trận `M`. Thay vào đó, nó tính:

```text
C = M^(1337^31337)
```

rồi leak một phần thông tin của ma trận `C`, bao gồm:

```text
- Eigenvalues của C trong GF(p^2)
- Prefix thập phân của C[0][0]
- Prefix thập phân của C[0][1]
```

Player cần phân tích source, dùng các dữ liệu leak này để khôi phục lại ma trận ban đầu `M`, từ đó lấy lại secret và ghép thành flag.

## Dữ liệu đề bài

Challenge cung cấp các dữ liệu chính sau:

```text
p = ...
hints = [...]
C0 = ...
C1 = ...
```

Trong đó:

```text
p
```

là prime 256-bit.

```text
hints
```

là hai eigenvalue của ma trận `C`.

```text
C0
C1
```

là prefix thập phân của hai phần tử:

```text
C[0][0]
C[0][1]
```

Người chơi không có toàn bộ ma trận `C`, chỉ có thông tin bị leak một phần.

## Cách chạy local

Bài này dùng Sage để generate challenge.

Chạy source bằng Sage:

```bash
sage chall.sage
```

Nếu muốn chạy solve mẫu:

```bash
python3 solve_chall.py
```

Output đúng sẽ có dạng:

```text
blockChainPTIT{...}
```

## File

- `chall.sage`: source chính của challenge, dùng để tạo ma trận từ secret và sinh dữ liệu leak.
- `solve_chall.py`: script solve mẫu cho người ra đề.
- `README.md`: mô tả đề, cách chạy và phân tích độ khó.
- `WRITEUP.md`: write-up chi tiết các bước giải và phân tích hướng khai thác.

## Hướng giải tổng quan

Ý tưởng chính của bài là khôi phục ma trận ban đầu:

```text
M = [a b]
    [c d]
```

từ thông tin leak của ma trận:

```text
C = M^(1337^31337)
```

Các bước giải chính:

1. Biểu diễn eigenvalue bị leak trong trường mở rộng `GF(p^2)`.
2. Gọi eigenvalue của `M` là `lambda`, khi đó eigenvalue của `C` là:

```text
mu = lambda^E
```

với:

```text
E = 1337^31337
```

3. Vì:

```text
gcd(E, p^2 - 1) = 1337
```

nên mỗi eigenvalue của `C` có 1337 candidate preimage.

4. Sinh toàn bộ 1337 candidate eigenvalue của `M`.
5. Dùng điều kiện trace để lọc candidate đúng:

```text
trace(M) = a + d
```

Trong đó `a` và `d` đều là số được tạo từ 16 byte printable ASCII.

6. Sau khi có eigenvalue đúng, dùng Cayley-Hamilton để biểu diễn:

```text
C = uM + vI
```

Từ đó có:

```text
C[0][1] = u*b
C[0][0] = u*a + v
```

7. Dùng prefix decimal của `C[0][0]`, `C[0][1]` kết hợp với giới hạn 16-byte printable để recover `a` và `b`.
8. Tính lại `d` từ trace:

```text
d = trace(M) - a
```

9. Tính lại `c` từ determinant:

```text
det(M) = ad - bc
```

suy ra:

```text
c = (ad - det(M)) * b^(-1) mod p
```

10. Ghép lại:

```text
secret = a || b || c || d
flag = blockChainPTIT{secret}
```

## Vì sao bài này là Hard?

Bài này được đánh giá là **Hard** vì nó không phải dạng matrix hoặc RSA cơ bản. Người chơi cần kết hợp nhiều mảng kiến thức toán học và crypto nâng cao.

Các điểm khó chính gồm:

```text
- Làm việc với ma trận trên trường hữu hạn GF(p).
- Phải hiểu eigenvalue trong trường mở rộng GF(p^2).
- Phải phân tích quan hệ giữa eigenvalue của M và eigenvalue của C = M^E.
- Không thể lấy căn lũy thừa một cách duy nhất vì có 1337 candidate.
- Cần dùng trace để lọc candidate đúng.
- Cần dùng Cayley-Hamilton để đưa C về dạng tuyến tính theo M.
- Chỉ có prefix decimal của C[0][0] và C[0][1], không có giá trị đầy đủ.
- Phải giải bài toán modular interval để recover a và b.
- Cần tận dụng điều kiện 16-byte printable ASCII.
- Sau đó mới recover được c, d và ghép lại flag.
```

Người chơi cần hiểu các kỹ thuật sau:

1. Phân tích source Sage.
2. Ma trận trên trường hữu hạn.
3. Trường mở rộng `GF(p^2)`.
4. Eigenvalue và conjugate trong finite field.
5. Lũy thừa ma trận.
6. Quan hệ giữa eigenvalue của `M` và `M^E`.
7. Căn trong nhóm nhân hữu hạn.
8. Lọc nghiệm bằng trace.
9. Determinant của ma trận 2x2.
10. Định lý Cayley-Hamilton.
11. Modular arithmetic.
12. Modular inverse.
13. Modular interval.
14. Lattice 2D / Gauss reduction.
15. Chuyển số nguyên về block 16 byte để dựng lại flag.

Ý tưởng quan trọng nhất là:

```text
Từ eigenvalue của C = M^E, ta khôi phục candidate eigenvalue của M, sau đó dùng trace và Cayley-Hamilton để đưa bài toán về recover từng block của secret.
```

Vì vậy bài phù hợp để xếp mức **Hard**.
