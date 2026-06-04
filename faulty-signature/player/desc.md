# faulty-signature

## Thông tin bài

- **Tên bài:** faulty-signature
- **Thể loại:** Crypto
- **Độ khó đề xuất:** Medium
- **Flag format:** `blockChainPTIT{}`

---

Một hệ thống chữ ký RSA sử dụng CRT để tăng tốc quá trình ký.

Tuy nhiên, trong mỗi lần ký, một bit của `dp` bị lỗi ngẫu nhiên. Server vẫn trả về chữ ký lỗi cho người chơi.

Bạn được phép gửi 10 message bất kỳ để lấy chữ ký lỗi. Sau đó, nếu gửi đúng một trong hai thừa số nguyên tố của modulus RSA, server sẽ trả về flag.

---

## Nhiệm vụ

Phân tích cơ chế ký RSA-CRT bị lỗi và khôi phục một thừa số của `N`.

---

## Kết nối

```bash
nc <host> <port>
```

---

## File được cung cấp

```text
player/chall.py
```
