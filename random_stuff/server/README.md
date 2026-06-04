# Pseud0 Random Generator

- **Category:** Crypto
- **Difficulty:** Medium
- **Flag format:** `blockChainPTIT{}`

## Ý tưởng triển khai

Challenge gồm 2 phần nhỏ.

`part1.py` và `part2.py` chỉ dùng để player đọc source và hiểu cơ chế mã hóa.  
Để tránh việc player chạy source rồi sinh ra dữ liệu ngẫu nhiên khác nhau mỗi lần, challenge dùng Docker service để trả về **một bộ instance cố định**.

Player lấy dữ liệu bằng:

```bash
nc <host> 1337
```

Service sẽ in ra:

```text
enc = ...
a = ...
c = ...
m = ...
lcg.next() = ...
hex_ct = ...
```

Sau đó player phân tích source trong `part1.py`, `part2.py` và viết solve để recover flag.

## Chạy local bằng Docker

Build image:

```bash
docker build -t prng-two-parts .
```

Run service:

```bash
docker run --rm -p 1337:1337 prng-two-parts
```

Kết nối thử:

```bash
nc 127.0.0.1 1337
```

Chạy solve:

```bash
python3 solve.py 127.0.0.1 1337
```

## Chạy bằng docker compose

```bash
docker compose up --build
```

Sau đó kết nối:

```bash
nc 127.0.0.1 1337
```

Hoặc chạy solve:

```bash
python3 solve.py 127.0.0.1 1337
```

## File

- `part1.py`: source phần 1, dùng LCG biến thể để sinh seed và AES key.
- `part2.py`: source phần 2, dùng phép biến đổi byte và XOR dây chuyền.
- `server.py`: service trả về fixed instance gồm `enc`, tham số LCG và `hex_ct`.
- `Dockerfile`: build service.
- `docker-compose.yml`: chạy service dễ hơn.
- `solve.py`: script solve mẫu theo host/port.
- `WRITEUP.md`: write-up chi tiết.

## Vì sao bài này là Medium?

Bài này được đánh giá là **Medium** vì nó không phải dạng decode đơn giản, nhưng cũng chưa tới mức Hard.

Người chơi phải giải 2 phần khác nhau:

```text
- Part 1: Recover seed của LCG biến thể từ output bị truncate.
- Part 2: Đảo ngược một phép biến đổi byte có XOR dây chuyền.
```

Ở phần 1, player cần hiểu công thức:

```text
S1 = a * seed^65537 + c mod m
```

Nhưng đề chỉ leak:

```text
S1 >> 20
```

Vì vậy cần brute force 20 bit thấp còn thiếu, sau đó dùng nghịch đảo modulo để khôi phục seed. Khi có seed, player phải derive AES key bằng SHA256 và decrypt ciphertext.

Ở phần 2, player cần nhận ra phép biến đổi byte có thể đảo ngược bằng cách xây bảng nghịch đảo cho hàm `g(v)`, sau đó xử lý lại XOR dây chuyền.

Các kỹ thuật cần dùng gồm:

1. Phân tích source Python.
2. Hiểu LCG / PRNG state.
3. Xử lý output bị truncate.
4. Brute force không gian nhỏ `2^20`.
5. Tính nghịch đảo modulo.
6. Dùng định lý Fermat nhỏ để đảo `seed^65537 mod m`.
7. Derive AES key bằng SHA256.
8. AES-ECB decrypt và unpad.
9. Xây inverse table cho hàm byte transformation.
10. Đảo XOR dây chuyền.
11. Ghép 2 phần plaintext để lấy flag.

