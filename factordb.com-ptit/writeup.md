# Write-up: factordb.com

## Thông tin bài

- **Tên bài:** factordb.com
- **Thể loại:** Crypto
- **Độ khó đề xuất:** Medium
- **Flag format:** `blockChainPTIT{}`
- **Flag:** `blockChainPTIT{y0u_f0und_th3_pr1m3s!!}`

---

## 1. Tổng quan bài

Challenge sử dụng RSA với hai prime 512-bit:

```text
N = p * q
e = 65537
c = flag^e mod N
```

Ngoài `n`, `e`, `c`, chương trình còn in ra một giá trị `leak`:

```python
leak = (0x1337 + p + q) ^ ((0x1337 * p * q) & (p | 0x1337137))
```

Mục tiêu là khai thác `leak` để khôi phục `p`, `q`, sau đó giải mã RSA.

---

## 2. Phân tích điểm yếu

Hàm leak chỉ phụ thuộc vào các phép toán bitwise và phép cộng/nhân trên `p`, `q`.

Điểm quan trọng là khi xét modulo `2^k`, giá trị:

```text
leak mod 2^k
```

chỉ phụ thuộc vào `p mod 2^k` và `q mod 2^k`.

Vì vậy, ta có thể khôi phục `p`, `q` từng bit từ thấp lên cao.

Ở mỗi bước `k`, ta thử 4 khả năng cho bit tiếp theo của `p` và `q`, rồi giữ lại trạng thái thỏa mãn đồng thời hai điều kiện:

```text
p_k * q_k ≡ n mod 2^k
F(p_k, q_k) ≡ leak mod 2^k
```

Trong đó:

```python
def F(p, q):
    return (0x1337 + p + q) ^ ((0x1337 * p * q) & (p | 0x1337137))
```

---

## 3. Khôi phục p và q bằng BFS

Ta bắt đầu từ trạng thái rỗng:

```text
p = 0, q = 0, k = 1
```

Tại bit thứ `k`, ta thử thêm `0` hoặc `2^(k-1)` vào mỗi số:

```python
poss = [
    (0, 0),
    (0, 2**(k-1)),
    (2**(k-1), 0),
    (2**(k-1), 2**(k-1))
]
```

Mỗi trạng thái hợp lệ được đưa vào queue. Khi tìm được trạng thái có:

```text
p * q = n
```

thì ta đã khôi phục thành công hai prime của RSA.

---

## 4. Giải mã RSA

Sau khi có `p`, `q`, ta tính:

```text
phi = (p - 1) * (q - 1)
d = e^(-1) mod phi
m = c^d mod n
```

Cuối cùng đổi `m` từ số nguyên về bytes để nhận flag.

---



Kết quả:

![alt text](image.png)

```text
blockChainPTIT{y0u_f0und_th3_pr1m3s!!}
```

---

## 5. Root cause

RSA không bị phá do kích thước `N` quá nhỏ, mà do chương trình tiết lộ một hàm phụ thuộc trực tiếp vào bit thấp của `p` và `q`.

Khi attacker có thể kiểm tra từng phần `p mod 2^k`, `q mod 2^k`, việc khôi phục toàn bộ prime trở thành bài toán brute-force có ràng buộc, thay vì phải factor `N` trực tiếp.
