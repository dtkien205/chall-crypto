from Crypto.Util.number import long_to_bytes


from fractions import Fraction
from typing import List, Optional
import itertools

def lagrange_at_zero(ys: List[int], xs: Optional[List[int]] = None, mod: Optional[int] = None) -> int:
    
    n = len(ys)
    if xs is None:
        xs = list(range(1, n + 1))
    if len(xs) != n:
        raise ValueError("xs và ys phải cùng độ dài")
    if len(set(xs)) != n:
        raise ValueError("Các x_i phải phân biệt")

    if mod is not None:
        total = 0
        for i in range(n):
            xi = xs[i] % mod
            yi = ys[i] % mod
            num = 1
            den = 1
            for j in range(n):
                if j == i:
                    continue
                xj = xs[j] % mod
                num = (num * (-xj % mod)) % mod            # ∏(-x_j)
                den = (den * ((xi - xj) % mod)) % mod      # ∏(x_i - x_j)
            li0 = (num * pow(den, -1, mod)) % mod          # num * den^{-1}
            total = (total + yi * li0) % mod
        return total % mod
    else:
        total = Fraction(0, 1)
        for i in range(n):
            xi = Fraction(xs[i], 1)
            yi = Fraction(ys[i], 1)
            num = Fraction(1, 1)
            den = Fraction(1, 1)
            for j in range(n):
                if j == i:
                    continue
                xj = Fraction(xs[j], 1)
                num *= -xj
                den *= (xi - xj)
            total += yi * (num / den)
        if total.denominator != 1:
            raise ValueError(f"Kết quả không nguyên: {total}")
        return int(total.numerator)


with open("shares.txt", 'rb') as f:
    lines = [ln.strip() for ln in f if b"-" in ln and ln.strip()]

names = []
xs_all = []
ys_all = []
for i, ln in enumerate(lines, start=1):
    name_b, hex_b = ln.split(b"-", 1)
    names.append(name_b.decode('utf-8'))
    xs_all.append(i)                       # x = vị trí trong danh sách (1..n)
    ys_all.append(int(hex_b.strip(), 16))  # y = int từ hex

# Shamir trên trường hữu hạn P-192 
P192 = int("FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFFFFFFFFFFFF", 16)

# CHỌN ĐÚNG 3 SHARE (k=3)
pick_names = ["Bob", "Khoi", "Dung"]
pick_idx = [names.index(n) for n in pick_names]  # tìm index theo danh sách 'names'

xs = [xs_all[i] for i in pick_idx]
ys = [ys_all[i] for i in pick_idx]

# Nội suy tại 0, mod p
secret = lagrange_at_zero(ys, xs, mod=P192)

# Ép về đúng 24 byte (192-bit) để không mất byte đầu
secret_bytes = long_to_bytes(secret, 24)

print("Dùng bộ:", pick_names, "với x =", xs)
print("Secret (hex):", secret_bytes.hex())
print("Secret (ASCII):", secret_bytes.decode('utf-8', errors='replace'))
