# Brainrot

## Thông tin bài

- **Tên bài:** Brainrot
- **Thể loại:** Crypto
- **Độ khó đề xuất:** Medium-Hard
- **Flag format:** `blockChainPTIT{}`

---

Sau nhiều lần thất bại với những hệ mật mã nghiêm túc, Decimus Cryptonicus quyết định tạo ra một thứ “mã hóa” cuối cùng. Lần này, ông ta không dùng RSA. Không dùng ECC. Không dùng stream cipher. Ông ta chỉ nhìn vào Unicode và nói:

> “Nếu ta dịch mỗi ký tự đi 8000 vị trí, rồi nhét nó vào UTF-16, chắc chắn không ai đọc được nữa.”

Và thế là **Rot8000** ra đời. Flag bị cắt thành nhiều block nhỏ, mỗi block bị biến đổi qua Unicode, sau đó được dùng làm hệ số của một đa thức. Nhưng Decimus vẫn chưa dừng lại. Ông ta lấy giá trị đa thức tại vài điểm cố định, rồi giảm modulo không chỉ một lần, mà là **hai lần**. Kết quả cuối cùng nhìn giống như một đống số vô nghĩa.
Nhưng trong crypto, thứ nhìn vô nghĩa chưa chắc đã an toàn.

---

## Nhiệm vụ

Bạn được cung cấp source code của chương trình.

Hãy phân tích cách flag bị biến đổi bởi:

```text
Rot8000
UTF-16
Polynomial evaluation
Double modulo
```

Từ các output được cho sẵn, hãy khôi phục lại flag ban đầu.

---

## File được cung cấp

```text
player/chall.sage
```

---

## Gợi ý

Các ký tự của flag không hoàn toàn ngẫu nhiên.

Khi một hệ phương trình có nghiệm nhỏ, lattice có thể giúp bạn tìm lại nghiệm đó.
