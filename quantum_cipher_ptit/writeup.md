# Writeup: Quantum Cipher

## Mô tả bài

Challenge cung cấp một service mã hóa dựa trên Qiskit. Người chơi có thể tương tác với menu gồm hai chức năng:

```text
1. Encrypt byte
2. Get Encrypted Flag
```

Giới hạn quan trọng của bài là chỉ được encrypt **1 byte tự chọn**. Mục tiêu là tận dụng đúng một lần encrypt này để khôi phục flag có format:

```text
blockChainPTIT{...}
```

Script giải kết nối tới service local tại:

```python
HOST, PORT = "127.0.0.1", 9100
```

và dùng prefix đã biết:

```python
PREFIX = "block"
```

để hỗ trợ recover secret. Các tham số chính của cipher trong solver là:

```python
N, R, BS = 8, 12, 256
```

Ý nghĩa:

```text
N  = 8 data qubit
R  = 12 round
BS = 256 = 2^8 amplitude cho mỗi block
```

---

## Phân tích

Cipher ban đầu dùng 16 qubit, gồm:

```text
8 data qubit + 8 key qubit
```

Tuy nhiên, key register không thật sự tạo ra trạng thái lượng tử phức tạp. Key chỉ được:

```text
1. Khởi tạo từ secret[0]
2. Bị flip bằng cổng X trong evolve_key
3. Dùng làm control cho các gate CRY
```

Vì key register luôn ở trạng thái cơ sở, ta có thể coi key như dữ liệu cổ điển. Khi đó:

```text
Nếu key bit = 1 -> apply RY(pi/15)
Nếu key bit = 0 -> bỏ qua
```

Do đó không cần mô phỏng đủ 16 qubit bằng Qiskit. Solver chỉ mô phỏng 8 data qubit bằng numpy.

Trong solve, các gate được khai báo trực tiếp dưới dạng ma trận:

```text
RY    : gate 1-qubit dùng trong add_key
ISWAP : gate 2-qubit dùng trong permutation
RZX   : gate 2-qubit dùng trong rxz_interaction
```

---

## Ý tưởng khai thác

Ta chỉ có 1 lần encrypt byte. Payload được chọn là:

```text
ff
```

Lý do chọn `ff`: do cách padding trong challenge, encrypt một byte `0xff` sẽ tạo ra 2 block:

```text
00000000 11111111
```

Tức là ta thu được 2 known plaintext-ciphertext pair:

```text
0x00 -> query block 0
0xff -> query block 1
```

Sau đó gọi option 2 để lấy encrypted flag. Vì biết flag bắt đầu bằng `block...` và kết thúc bằng `}`, ta có thêm các known pair:

```text
'b' -> flag block 0
'l' -> flag block 1
'o' -> flag block 2
'c' -> flag block 3
'k' -> flag block 4
'}' -> flag block cuối
```

Trong `main()`, solver tạo known pairs theo logic này:

```python
kp = [(0x00, q[0]), (0xff, q[1])]
kp += [(ord(ch), f[i]) for i, ch in enumerate(PREFIX)]
kp += [(ord("}"), f[-1])]
```

Tập known pairs này là dữ liệu đầu vào để recover secret.

---

## Mô phỏng nhanh 8-qubit

### Hàm `g1()`

Hàm `g1(st, m, q)` dùng để apply gate 1-qubit lên qubit `q`.

```python
def g1(st, m, q):
    M = st.shape[0]
    a = st.reshape((M,) + (2,) * N)
    ax = 1 + N - 1 - q
    a = np.moveaxis(a, ax, -1) @ m.T
    return np.moveaxis(a, -1, ax).reshape(M, BS)
```

Ý nghĩa:

```text
st shape = (M, 256)
M        = số state đang mô phỏng cùng lúc
256      = số amplitude của 8 qubit
```

Hàm reshape vector 256 chiều thành tensor 8 qubit, đưa qubit cần xử lý ra cuối, nhân ma trận gate, rồi reshape lại thành vector 256 chiều.

### Hàm `g2()`

Hàm `g2(st, m, q0, q1)` dùng để apply gate 2-qubit như `ISWAP` hoặc `RZX`.

```python
def g2(st, m, q0, q1):
    M = st.shape[0]
    a = st.reshape((M,) + (2,) * N)
    ax0, ax1 = 1 + N - 1 - q0, 1 + N - 1 - q1
    a = np.moveaxis(a, [ax1, ax0], [-2, -1])
    sh = a.shape
    a = (a.reshape(-1, 4) @ m.T).reshape(sh)
    return np.moveaxis(a, [-2, -1], [ax1, ax0]).reshape(M, BS)
```

Vì 2 qubit có 4 trạng thái cơ sở:

```text
|00>, |01>, |10>, |11>
```

nên hàm reshape về vector 4 chiều rồi nhân với ma trận gate 4x4.

---

## Hàm mã hóa `enc_batch()`

Đây là hàm mô phỏng toàn bộ quá trình encrypt cho nhiều secret candidate và nhiều plaintext byte cùng lúc.

Input:

```text
secs = nhiều secret candidate, mỗi secret dài 12 byte
xs   = danh sách plaintext byte đã biết
```

Ban đầu, hàm tạo state:

```python
st = np.zeros((C, L, BS), complex)
for j, x in enumerate(xs):
    st[:, j, x] = 1
```

Trong đó:

```text
C  = số secret candidate
L  = số known plaintext
BS = 256
```

Mỗi plaintext byte `x` được biểu diễn thành basis state `|x>`.

Sau đó hàm chạy 12 round. Mỗi round gồm 3 lớp.

### 1. Add key

```python
mask = ((col >> K[i]) & 1).astype(bool)
if mask.any():
    rows = np.repeat(mask, L)
    st[rows] = g1(st[rows], RY, i)
```

Nếu bit key tương ứng bằng 1, solver apply `RY` lên data qubit. Đây là bản rút gọn của `CRY` trong challenge do key register luôn classical.

### 2. Permutation

```python
for i in range(N):
    st = g2(st, ISWAP, P[i], P[(i + 1) % N])
```

Lớp này mô phỏng chuỗi gate `ISWAP`.

### 3. RZX interaction

```python
for a, b in E:
    st = g2(st, RZX, a, b)
```

Lớp này mô phỏng các gate `RZX` trên các cặp qubit cố định.

Sau khi hết 12 round, hàm trả về ciphertext state cho từng candidate và từng plaintext.

---

## Recover secret bằng local search

Secret cần recover có độ dài:

```text
12 byte = 96 bit
```

Không thể brute force `2^96` khả năng. Vì vậy solver dùng greedy local search.

### Hàm `losses()`

```python
def losses(secs, xs, tg):
    d = enc_batch(secs, xs) - tg[None]
    return np.sum(np.abs(d) ** 2, axis=(1, 2))
```

Hàm này tính độ sai giữa ciphertext mô phỏng và ciphertext thật:

```text
loss = tổng |cipher_mô_phỏng - cipher_thật|^2
```

Nếu secret đúng thì loss gần 0.

### Hàm `candidates()`

```python
def candidates(sec):
    b = np.frombuffer(sec, dtype=np.uint8).copy()
    out = np.tile(b, (96, 1))

    for i in range(96):
        out[i, i // 8] ^= 1 << (i % 8)

    return out
```

Hàm này tạo 96 candidate mới từ secret hiện tại. Mỗi candidate là secret cũ nhưng bị flip đúng 1 bit:

```text
candidate 0  = flip bit 0
candidate 1  = flip bit 1
...
candidate 95 = flip bit 95
```

Nhờ vậy mỗi bước local search có thể thử toàn bộ 96 hướng đi.

### Hàm `search()`

Hàm `search()` là phần recover secret chính.

Luồng hoạt động:

```text
1. Random secret 12 byte.
2. Tính loss ban đầu.
3. Tạo 96 candidate bằng cách flip từng bit.
4. Tính loss của cả 96 candidate.
5. Chọn candidate có loss nhỏ nhất.
6. Nếu loss giảm thì cập nhật secret.
7. Nếu loss gần 0 thì dừng.
8. Nếu bị kẹt thì restart.
```

Trong code, phần chọn candidate tốt nhất là:

```python
cs = candidates(sec)
ls = losses(cs, xs, tg)
i = int(np.argmin(ls))
```

Nếu candidate tốt nhất không cải thiện loss thì dừng restart hiện tại:

```python
if ls[i] >= cur:
    break
```

Nếu cải thiện thì cập nhật secret:

```python
sec, cur = bytes(cs[i]), float(ls[i])
```

Khi loss nhỏ hơn `1e-6`, solver coi như đã tìm đúng secret.

---

## Lấy ciphertext từ service

Solver dùng socket để tương tác trực tiếp với service.

### Hàm `ru()`

```python
def ru(s, tok=b"> ", timeout=300):
```

Hàm này đọc dữ liệu cho đến khi gặp token mong muốn, ví dụ prompt `> ` hoặc chuỗi `one hex byte`.

### Hàm `read_list()`

```python
def read_list(s, timeout=1200):
```

Hàm này đọc đến khi gặp dấu `]`, tức kết thúc list ciphertext. Cách này tránh lỗi timeout khi server local dùng Qiskit encrypt flag lâu.

### Hàm `parse()`

Service in ciphertext dạng list số phức, ví dụ:

```text
[np.complex128(...), np.complex128(...), ...]
```

Hàm `parse()` tìm đoạn từ `[` đến `]`, sau đó dùng namespace giả để convert `np.complex128(...)` thành số phức Python, rồi chuyển thành numpy array.

### Hàm `get()`

Hàm `get()` thực hiện toàn bộ tương tác khai thác:

```text
1. Kết nối tới 127.0.0.1:9100.
2. Chọn option 1.
3. Gửi ff.
4. Nhận ciphertext query.
5. Chọn option 2.
6. Nhận ciphertext flag.
```

Trong code:

```python
s.sendall(b"1\n")
ru(s, b"one hex byte", 60)
s.sendall(b"ff\n")
q = parse(read_list(s, 600))

s.sendall(b"2\n")
f = parse(read_list(s, 1200))
```

Sau đó reshape ciphertext thành các block 256 amplitude:

```python
return q.reshape(-1, BS), f.reshape(-1, BS)
```

---

## Giải mã flag

Sau khi recover được secret, solver dựng toàn bộ 256 ciphertext state tương ứng với 256 plaintext byte có thể có:

```python
cols = np.array([enc(sec, i) for i in range(256)])
```

Với mỗi block ciphertext của flag, solver tìm plaintext byte có state khớp nhất:

```python
flag = bytes(int(np.argmax(np.abs(cols.conj() @ c))) for c in f)
```

Ý nghĩa:

```text
cols.conj() @ c
```

là inner product giữa ciphertext block thật và 256 ciphertext state ứng viên.

Byte nào cho giá trị lớn nhất thì đó là plaintext byte tương ứng.

---

## Root cause

Lỗ hổng của bài nằm ở thiết kế cipher.

### 1. Key register không thật sự lượng tử

Key luôn ở basis state, nên có thể thay circuit 16-qubit bằng simulator 8-qubit. Điều này làm không gian tính toán giảm từ:

```text
2^16 = 65536 amplitude
```

xuống:

```text
2^8 = 256 amplitude
```

### 2. Output leak toàn bộ state vector của data qubit

Mỗi ciphertext block là 256 số phức, tương ứng toàn bộ state của 8 data qubit. Điều này cho attacker rất nhiều thông tin để so khớp.

### 3. Padding tạo thêm known plaintext

Chỉ với một lần encrypt `ff`, attacker vẫn có được 2 plaintext-ciphertext pair:

```text
0x00 -> q[0]
0xff -> q[1]
```

---

## Kết luận

Bài bị phá bằng cách rút gọn quantum circuit về mô phỏng 8-qubit, tận dụng known plaintext từ padding và flag format, sau đó recover 96-bit secret bằng greedy local search. Khi đã có secret, ta dựng 256 ciphertext state tương ứng với mọi byte plaintext và match từng block ciphertext của flag để khôi phục:

![alt text](image.png)
