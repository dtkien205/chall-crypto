# babyDLP

## Thông tin bài

- **Tên bài:** babyDLP
- **Thể loại:** Crypto
- **Độ khó đề xuất:** Hard
- **Flag format:** `blockChainPTIT{}`

---

Sau nhiều lần thất bại với những hệ mật mã phức tạp, vị hoàng đế quyết định yêu cầu tạo ra một hệ thống cuối cùng. Lần này không phải mã hóa. Lần này là **chữ ký số**. Ông ấy tự tin tuyên bố:
> “Không ai có thể giả mạo chữ ký của ta, vì nonce của hệ thống này là không thể đoán được.”

Để tăng độ an toàn, ông ta không dùng một nonce mà dùng **hai nonce**. Và để sinh nonce thật “ngẫu nhiên”, ông ta chọn một hàm cực kỳ quen thuộc:
`
CRC32
`
Một nonce 32-bit có vẻ nhỏ. Nhưng hai nonce 32-bit thì chắc là an toàn hơn nhiều, đúng không?

---

## Nhiệm vụ

Bạn được cung cấp source code của dịch vụ chữ ký số.

Server cho phép bạn yêu cầu ký các message tùy ý, đồng thời công khai public key.

Hãy phân tích hệ thống, khai thác điểm yếu trong cách sinh nonce và khôi phục flag.

---

## Kết nối

```bash
nc <host> <port>
```

---

## File được cung cấp

```text
player/babydlp.sage
```
