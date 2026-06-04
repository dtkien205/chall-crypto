# Quantum Cipher PTIT

## Thể loại
- Crypto / custom block cipher / quantum-inspired statevector

- Độ khó: Khó

## Mô tả đề bài
Một thuật toán mã hóa lượng tử độc quyền vừa được 'ra lò'. Luật chơi của server rất đơn giản: người chơi được phép đưa vào mã hóa đúng một byte tùy chọn duy nhất, sau đó yêu cầu xuất ciphertext của flag. Liệu chỉ với một 1 truy vấn, có ai đủ sức crack thành công thuật toán này và lấy được flag không?

## Kết nối
```bash
nc <HOST> 9100
```

## Flag format
```text
blockChainPTIT{...}
```

## Gợi ý 
- Key register có thật sự ở trạng thái chồng chập không?
- Hãy chú ý cách chia block và padding trong hàm encrypt.
