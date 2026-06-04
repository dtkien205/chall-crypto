# Double Dream

## Mô tả đề

Server sử dụng Double DES để mã hóa dữ liệu. Mỗi lượt kết nối, server sinh một khóa bí mật theo dạng:

```python
key = b"Dream_" + os.urandom(4) + b"Hacker"
key1 = key[:8]
key2 = key[8:]
```

Sau đó server tạo hai DES cipher ở chế độ ECB:

```python
cipher1 = DES.new(key1, DES.MODE_ECB)
cipher2 = DES.new(key2, DES.MODE_ECB)
```

Hàm mã hóa và giải mã là:

```python
encrypt = lambda x: cipher2.encrypt(cipher1.encrypt(x))
decrypt = lambda x: cipher1.decrypt(cipher2.decrypt(x))
```

Server cho người chơi một hint là ciphertext của plaintext đã biết:

```python
encrypt(b"DreamHack_blocks")
```

Nhiệm vụ của người chơi là gửi một ciphertext dạng hex sao cho sau khi server giải mã, plaintext nhận được là:

```python
b"give_me_the_flag"
```

Nếu đúng, server sẽ in flag.

Flag format: `blockChainPTIT{...}`

## Difficulty

**Đề xuất mức độ: Medium**

Lý do:

+ **Ý tưởng chính là Meet-in-the-Middle:** Double DES là dạng bài kinh điển. Nếu người chơi đã biết kỹ thuật này, bài khá thẳng và có thể solve nhanh.

+ **Có bẫy đọc source:** Dòng `os.urandom(4)` làm người chơi dễ nghĩ rằng phải brute-force 4 bytes liên tục. Nhưng do cách cắt khóa, thực tế là:

```text
key1 = b"Dream_" + 2 unknown bytes
key2 = 2 unknown bytes + b"Hacker"
```

Vì vậy mỗi nửa khóa chỉ có `2^16` khả năng.

+ **Giới hạn 15 giây tạo áp lực:** Brute-force ngây thơ toàn bộ `2^32` khả năng sẽ không kịp. Người chơi phải nhận ra Meet-in-the-Middle để giảm xuống khoảng `2^16 + 2^16` phép DES.

+ **Code solve không dài:** Một script Python dùng dictionary là đủ. Vì vậy bài phù hợp cho mức beginner nâng cao hoặc medium nhập môn.

## Cách chạy local bằng Docker

Build và chạy service:

```bash
docker compose up --build
```

Kết nối thử:

```bash
nc localhost 8573
```

Thay flag thật trong file `flag` trước khi deploy.

## Files

```text
chall.py             Source challenge
flag                 Fake flag để test local
Dockerfile           Docker image cho service
docker-compose.yml   Chạy service local ở port 8573
requirements.txt     Python dependencies
README.md            Mô tả đề và difficulty
```

