# factor.com

## Thông tin bài

- **Tên bài:** factor.com
- **Thể loại:** Crypto
- **Độ khó đề xuất:** Medium
- **Flag format:** `blockChainPTIT{}`


## Nhiệm vụ

Bạn được cung cấp source code của dịch vụ mã hóa RSA.

Mỗi lần kết nối, server sinh một modulus `N` mới bằng cách nhân nhiều số nguyên tố có kích thước ngẫu nhiên, sau đó in ra `N`, `e`, `c`.

Hãy phân tích cấu trúc của `N`, khai thác các prime factor nhỏ và khôi phục flag.

---

## Kết nối

```bash
nc <host> <port>
```

---

## File được cung cấp

```text
player/server.py
```
