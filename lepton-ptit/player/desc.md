# lepton

## Thông tin bài

- **Tên bài:** lepton
- **Thể loại:** Crypto
- **Độ khó đề xuất:** Hard
- **Flag format:** `blockChainPTIT{}`

---

Trong những ngày cuối cùng của thời kỳ hoàng kim trí tuệ La Mã, triết gia **Lucius Isogenius** xuất hiện trước Viện Nguyên lão với một ý tưởng mã hóa kỳ lạ.

Ông cho rằng số nguyên tố, nghịch đảo và phép modulo thông thường chỉ là công cụ thô sơ. Thay vào đó, ông xây dựng một hệ mã dựa trên các bước biến đổi đường cong elliptic, nơi thông điệp được dẫn qua một chuỗi **isogeny** trong không gian khó quan sát.

Hệ thống có vẻ rất chắc chắn: mỗi lần tương tác, server sinh một đường cong trung gian, nhận một điểm từ người chơi, áp dụng secret isogeny rồi dùng tọa độ điểm ảnh để tạo khóa AES mã hóa flag.

Nhưng trong mật mã, đôi khi điều nguy hiểm nhất không nằm ở thuật toán chính, mà nằm ở cách chương trình xử lý ngoại lệ.

---

## Nhiệm vụ

Bạn được cung cấp source code của dịch vụ mã hóa dựa trên isogeny.

Hãy phân tích cách server xử lý điểm đầu vào, tận dụng phản hồi của chương trình để khôi phục secret vector và giải mã flag.

---

## Kết nối

```bash
nc <host> <port>
```

---

## File được cung cấp

```text
player/chall.sage
```
