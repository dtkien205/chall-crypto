# Write-up: Shamir Secret Sharing

## Thông tin bài

- **Tên bài:** Shamir Secret Sharing
- **Thể loại:** Crypto / Secret Sharing
- **Dạng bài:** Jeopardy
- **Độ khó đề xuất:** Trung bình
- **Flag:** `blockChainPTIT{s3cr3t_s}`

![alt text](image.png)

## 1. Mô tả đề bài

Đề bài cung cấp một file `shares.txt` gồm 6 dòng dữ liệu. Mỗi dòng có dạng:

```text
Name-hex_value
```

Nội dung file:

```text
Bob-49c9cb819bf5cdcfe59c7dacfc430e79dbb0cb67a87aa975
Sang-0db8a847b72bc841beeb1a21c0406983ffab9100d08823153
Khoi-17ae9a50ef978b4584adbda1609f18c7907c402394760b19
Long-fe360d021286e34ca790d03d120c900d9cfa5bab4c5636c4
Dung-8f20dc8edb8a8c31575ad9ef184efe15203362a43022b457
Steve-ca6f08f74aa285f3940bdab7736662dc1a27550e3fdb83d0
```

Mục tiêu là khôi phục secret ban đầu từ các share đã cho.

---

## 2. Nhận xét ban đầu

Các giá trị trong file có dạng giống các share trong cơ chế **Shamir Secret Sharing**.

Trong Shamir Secret Sharing:

- Secret được ẩn trong giá trị `f(0)`.
- Mỗi share là một điểm trên đa thức: `(x_i, y_i)`.
- Nếu threshold là `k = 3`, chỉ cần bất kỳ 3 share hợp lệ là có thể khôi phục lại secret.
- Nếu có ít hơn 3 share thì không thể khôi phục được secret.

Ở bài này, ta có thể hiểu:

```text
Bob   -> x = 1
Sang  -> x = 2
Khoi  -> x = 3
Long  -> x = 4
Dung  -> x = 5
Steve -> x = 6
```

Phần sau dấu `-` là giá trị `y`, được biểu diễn ở dạng hex.

---

## 3. Kiến thức sử dụng

Bài sử dụng **nội suy Lagrange trên trường hữu hạn** để khôi phục `f(0)`.

Công thức tổng quát:

```text
f(0) = Σ y_i * L_i(0)
```

Trong đó:

```text
L_i(0) = ∏ (-x_j) / (x_i - x_j)
```

Vì bài làm việc trên trường hữu hạn, phép chia được thay bằng phép nhân với nghịch đảo modulo.

Bài sử dụng modulus P-192:

```python
P192 = int("FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFFFFFFFFFFFF", 16)
```

Đây là một số nguyên tố 192-bit, tức secret tối đa dài:

```text
192 bit = 24 bytes
```

---

## 4. Các bước giải

### Bước 1: Đọc file share

Ta đọc từng dòng trong `shares.txt`, tách tên và giá trị hex.

Ví dụ:

```text
Bob-49c9cb819bf5cdcfe59c7dacfc430e79dbb0cb67a87aa975
```

Tách ra được:

```text
Name = Bob
y = 0x49c9cb819bf5cdcfe59c7dacfc430e79dbb0cb67a87aa975
```

---

### Bước 2: Gán x cho từng share

Do đề không cho trực tiếp giá trị `x`, ta lấy `x` theo thứ tự dòng trong file:

```text
Bob   -> x = 1
Sang  -> x = 2
Khoi  -> x = 3
Long  -> x = 4
Dung  -> x = 5
Steve -> x = 6
```

---

### Bước 3: Chọn 3 share bất kỳ

Vì threshold là `k = 3`, ta chọn 3 share bất kỳ.

Ví dụ chọn:

```python
pick_names = ["Bob", "Khoi", "Long"]
```

Khi đó:

```text
Bob  -> x = 1
Khoi -> x = 3
Long -> x = 4
```

---

### Bước 4: Nội suy Lagrange tại x = 0

Ta dùng nội suy Lagrange để tính lại secret:

```text
secret = f(0)
```

Tất cả phép toán được thực hiện modulo `P192`.

---

### Bước 5: Chuyển secret từ integer sang bytes

Sau khi tính được secret ở dạng số nguyên, ta chuyển về bytes:

```python
secret_bytes = long_to_bytes(secret, 24)
```

Cần ép về 24 bytes vì secret nằm trong trường 192-bit.

---

### Bước 6: Decode bytes thành chuỗi

Cuối cùng decode bytes sang ASCII:

```python
print(secret_bytes.decode())
```

Kết quả thu được flag.

---

## 6. Kiểm chứng chọn 3 share khác

Vì đây là Shamir Secret Sharing với threshold `k = 3`, nên chọn bất kỳ 3 share khác nhau đều có thể khôi phục lại secret.

Ví dụ các bộ sau đều ra cùng flag:

```python
["Bob", "Khoi", "Long"]
["Sang", "Dung", "Steve"]
["Bob", "Sang", "Steve"]
["Khoi", "Long", "Dung"]
```

Tất cả đều khôi phục được:

```text
blockChainPTIT{s3cr3t_s}
```

---

## 7. Đánh giá độ khó

Độ khó đề xuất:

```text
Trung bình
```

Lý do:

Bài không chỉ là decode hex/base64 thông thường mà yêu cầu người chơi nhận ra cơ chế **Shamir Secret Sharing**, hiểu rằng các share là các điểm trên đa thức, sau đó dùng **nội suy Lagrange trên trường hữu hạn** để khôi phục secret tại `f(0)`.

Với người đã quen Crypto CTF, bài này không quá khó. Tuy nhiên với người mới, phần toán học về đa thức, modulo prime và nghịch đảo modulo khiến bài có độ khó cao hơn các bài encoding cơ bản.

---
