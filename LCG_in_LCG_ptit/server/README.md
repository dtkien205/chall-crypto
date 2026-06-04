# LCG in LCG

- **Category:** Crypto
- **Difficulty:** Hard
- **Flag format:** `blockChainPTIT{}`

## Ý tưởng triển khai

`chal.py` chỉ dùng để player đọc source và hiểu cơ chế mã hóa.  
Để tránh việc player chạy `chal.py` rồi bị sinh ra `p`, `leak`, `ct` khác nhau mỗi lần, challenge dùng Docker service để trả về **một bộ instance cố định**.

Player lấy dữ liệu bằng:

```bash
nc <host> 1337
```

Service sẽ in ra:

```text
p = ...
leak = [...]
ct = [...]
```

Sau đó player phân tích source trong `chal.py` và viết solve để recover flag.

## Chạy local bằng Docker

Build image:

```bash
docker build -t lcg-in-lcg .
```

Run service:

```bash
docker run --rm -p 1337:1337 lcg-in-lcg
```

Kết nối thử:

```bash
nc 127.0.0.1 1337
```

## Chạy bằng docker compose

```bash
docker compose up --build
```

Sau đó kết nối:

```bash
nc 127.0.0.1 1337
```

## File

- `chal.py`: source để hiểu cách dữ liệu được sinh và flag được XOR.
- `server.py`: service trả về fixed `p`, `leak`, `ct`.
- `Dockerfile`: build service.
- `docker-compose.yml`: chạy service dễ hơn.
- `solve.py`: script solve mẫu cho người ra đề.
- `writeup.md`: write-up chi tiết.

## Vì sao bài này là Hard?

Bài này được đánh giá là **Hard** vì nó không phải dạng LCG recovery cơ bản.

Ở LCG thông thường, người chơi chỉ cần một vài output liên tiếp để recover một cặp `(a, b)`. Tuy nhiên trong bài này:

```text
- State chính không dùng một affine map cố định.
- Có nhiều cặp (a, b) khác nhau.
- Thứ tự chọn (a, b) bị điều khiển bởi một LCG phụ.
- Không thể áp dụng trực tiếp công thức recover LCG cơ bản.
```

Người chơi cần tự nhận ra rằng mỗi transition `leak[i] -> leak[i+1]` là một điểm thuộc một affine line modulo `p`. Sau đó phải gom nhóm các transition có cùng affine map, lọc các line thật, khôi phục sequence map, tìm chu kỳ, rồi mới predict được state tiếp theo.

Các kỹ thuật cần dùng gồm:

1. Phân tích source crypto có generator lồng nhau.
2. Hiểu affine transformation trên trường hữu hạn.
3. Biết xử lý phương trình modulo prime.
4. Tính nghịch đảo modulo.
5. Recover affine map từ hai transition.
6. Gom nhóm nhiều transition theo cùng một map.
7. Phân biệt line thật và line ngẫu nhiên.
8. Khôi phục pattern map.
9. Tìm chu kỳ của pattern.
10. Predict state tương lai.
11. Dựng keystream từ byte thấp của state.
12. XOR ngược ciphertext để lấy flag.

Ý tưởng quan trọng nhất là:

```text
Các transition dùng cùng một cặp (a, b) sẽ nằm trên cùng một đường affine modulo p.
```

Đây không phải hướng suy luận hiển nhiên, đặc biệt với người chơi chỉ quen các bài encoding hoặc LCG cơ bản. Vì vậy bài phù hợp để xếp mức **Hard**.


