# Square Flag

- **Category:** Crypto
- **Difficulty:** Medium
- **Flag format:** `blockChainPTIT{}`

## Mô tả challenge

Một đoạn chương trình Python đã biến đổi flag thành một danh sách số nguyên bằng phép nhân ma trận trên modulo `0x10001`.

Người chơi được cung cấp:

- `chall.py`: source tạo output từ flag, src này có tác dụng cho player biết cách encode còn result để giải ở phần comment cuối cùng trong file này.
- `M.py`: ma trận `64 x 64` dùng trong phép biến đổi.

## Output

```python
[14140, 56542, 61977, 60133, 30471, 32195, 44995, 29262, 46212, 21678, 8903, 59545, 30525, 28288, 56409, 40401, 46928, 49915, 21097, 65536, 42053, 36354, 43245, 42278, 24413, 11965, 37110, 55398, 19383, 46640, 173, 39145, 57122, 60357, 29552, 124, 48314, 1770, 42968, 35123, 32018, 4581, 49412, 48051, 29447, 2105, 60351, 63659, 49440, 8432, 31717, 36544, 43066, 9135, 62145, 17634, 31696, 56963, 20529, 17095, 18304, 54459, 52072, 36047]
```

## Gợi ý

Mỗi ký tự của flag có thể được xem như một ẩn số trong một hệ phương trình tuyến tính modulo `65537`.

## Độ khó: Medium

Bài này được đánh giá ở mức **Medium** vì người chơi không thể giải chỉ bằng cách decode đơn giản hoặc thay trực tiếp vào một công thức có sẵn.

Ý tưởng chính của bài là phải nhận ra output được tạo ra từ phép nhân ma trận với flag:

```text
M * flag ≡ result mod 65537
```
Trong đó, mỗi ký tự của flag được xem như một ẩn số dưới dạng giá trị ASCII. Vì vậy, người chơi cần chuyển bài toán về một hệ phương trình tuyến tính trong modulo 65537, sau đó giải hệ này bằng khử Gauss hoặc Gauss-Jordan trong số học modulo.


Người chơi cần thực hiện các bước chính như:

- Xác định mỗi ký tự của flag là một biến chưa biết.
- Hiểu rằng đoạn code đang nhân ma trận M với vector flag.
- Lập hệ phương trình tuyến tính modulo 65537.
- Biết 65537 là số nguyên tố, nên có thể tính nghịch đảo modulo.
- Dùng khử Gauss hoặc Gauss-Jordan để giải hệ.
- Tận dụng format flag blockChainPTIT{...} làm điều kiện bổ sung nếu cần.
- Chuyển các giá trị số sau khi giải được về ký tự ASCII để lấy flag.