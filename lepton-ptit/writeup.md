# Write-up: lepton

## Thông tin bài

- **Tên bài:** lepton
- **Thể loại:** Crypto
- **Độ khó đề xuất:** Hard
- **Flag format:** `blockChainPTIT{}`
- **Flag:** `blockChainPTIT{1_R34lly_1n_l0v3_w17h_crypt0}`

---

## 1. Tổng quan bài

Challenge cung cấp một service mã hóa dựa trên isogeny.

Mỗi lần tương tác, server sinh một đường cong Montgomery trung gian rồi in ra hệ số của đường cong:

```text
[>] Intermidiate montgomery curve: a2
```

Sau đó người chơi gửi một điểm `P` trên đường cong. Server áp dụng một secret isogeny lên điểm này, lấy tọa độ `x` của ảnh `Q = phi(P)`, rồi hash tọa độ đó để tạo khóa AES mã hóa flag.

Mục tiêu là khôi phục secret vector dùng trong isogeny, từ đó tính lại cùng khóa AES và giải mã flag.

---

## 2. Phân tích source

Phần quan trọng nằm ở đoạn xử lý input của server:

```python
P = E([int(x) for x in input().split(",")])
E, phi = walk_isogeny(E, secret_vector)
E_final = E.montgomery_model()
phi = E.isomorphism_to(E_final) * phi
Q = phi(P)
secret_key = sha256(str(Q.xy()[0]).encode()).digest()
```

Nếu mọi thứ hợp lệ, server trả về ciphertext AES của flag.

Nhưng toàn bộ đoạn này lại nằm trong `try/except`:

```python
try:
    ...
    print(cipher.encrypt(pad(FLAG.encode(), 16)).hex())
except:
    print("[!] Invalid input")
```

Điểm yếu nằm ở dòng:

```python
Q.xy()[0]
```

Trong SageMath, nếu `Q` là điểm vô cực, thao tác lấy tọa độ bằng `.xy()` sẽ gây lỗi. Lỗi này bị server bắt lại và in ra:

```text
[!] Invalid input
```

Vì vậy phản hồi của server trở thành một oracle cho biết điểm `P` sau khi đi qua secret isogeny có bị đưa về điểm vô cực hay không.

---

## 3. Ý tưởng oracle

Secret vector có dạng nhị phân:

```text
secret_vector[i] ∈ {0, 1}
```

Mỗi bit tương ứng với một prime nhỏ `ell_i` trong danh sách `ells`.

Trong hàm `walk_isogeny()`, nếu `secret_vector[i] = 1`, prime `ell_i` được đưa vào bậc của kernel isogeny:

```python
order = prod(ells[i] for i in range(len(ells)) if exponent_vector[i] == 1)
```

Do đó, để kiểm tra bit thứ `i`, ta gửi một điểm `P` có bậc chia hết cho `ell_i`, sau đó rút về điểm có đúng bậc `ell_i`:

```python
P = E.random_point()
while P.order() % ells[i]:
    P = E.random_point()
P = P * (P.order() // ells[i])
```

Nếu `ell_i` nằm trong secret kernel, điểm này sẽ bị isogeny đưa về điểm vô cực. Khi server gọi `Q.xy()`, chương trình lỗi và in ra `Invalid input`.

Vì vậy:

```text
Server trả Invalid input  => secret_vector[i] = 1
Server trả ciphertext     => secret_vector[i] = 0
```

Lặp lại với toàn bộ danh sách `ells`, ta khôi phục được toàn bộ secret vector.

---

## 4. Khôi phục secret vector

Với mỗi vòng, server in ra hệ số `a2` của đường cong Montgomery hiện tại. Ta dựng lại đường cong trong Sage:

```python
E = EllipticCurve(F, [0, a2, 0, 1, 0])
E.set_order(4 * prod(ells))
```

Sau đó tạo điểm test bậc `ell_i` và gửi lên server.

Code kiểm tra phản hồi:

```python
resp = send_point(s, f, P)
secret.append(1 if b"Invalid" in resp else 0)
```

Sau `len(ells)` lần, ta thu được đầy đủ secret vector.

---

## 5. Tính lại khóa AES

Sau khi đã biết `secret_vector`, ta cần lấy một ciphertext hợp lệ từ server.

Ta gửi một điểm ngẫu nhiên `P` sao cho server trả ciphertext thay vì `Invalid input`. Khi đó ta lưu lại:

```text
E
P
ciphertext
```

Vì đã biết secret vector, ta có thể tự chạy lại cùng phép isogeny trên máy local:

```python
E2, phi = walk_isogeny(E, secret)
E3 = E2.montgomery_model()
phi = E2.isomorphism_to(E3) * phi
Q = phi(P)
```

Sau đó tạo lại AES key giống server:

```python
key = sha256(str(Q.xy()[0]).encode()).digest()
```

Cuối cùng giải mã ciphertext để lấy flag.

---

![alt text](image.png)

```text
blockChainPTIT{1_R34lly_1n_l0v3_w17h_crypt0}
```



