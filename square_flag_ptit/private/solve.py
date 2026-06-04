import sys
sys.path.append("src")
from M import M

mod = 0x10001
n = 64
result = [14140, 56542, 61977, 60133, 30471, 32195, 44995, 29262, 46212, 21678, 8903, 59545, 30525, 28288, 56409, 40401, 46928, 49915, 21097, 65536, 42053, 36354, 43245, 42278, 24413, 11965, 37110, 55398, 19383, 46640, 173, 39145, 57122, 60357, 29552, 124, 48314, 1770, 42968, 35123, 32018, 4581, 49412, 48051, 29447, 2105, 60351, 63659, 49440, 8432, 31717, 36544, 43066, 9135, 62145, 17634, 31696, 56963, 20529, 17095, 18304, 54459, 52072, 36047]

A = []
for i in range(n):
    row = [int(M[i][j]) % mod for j in range(n)]
    row.append(result[i] % mod)
    A.append(row)

# Add known flag format: blockChainPTIT{...}
prefix = b"blockChainPTIT{"
for idx, value in enumerate(prefix):
    row = [0] * n
    row[idx] = 1
    row.append(value)
    A.append(row)

row = [0] * n
row[-1] = 1
row.append(ord("}"))
A.append(row)

rows = len(A)
cols = n
r = 0
pivot_cols = []

for c in range(cols):
    pivot = None
    for i in range(r, rows):
        if A[i][c] % mod != 0:
            pivot = i
            break

    if pivot is None:
        continue

    A[r], A[pivot] = A[pivot], A[r]

    inv = pow(A[r][c], -1, mod)
    A[r] = [(x * inv) % mod for x in A[r]]

    for i in range(rows):
        if i != r and A[i][c] % mod != 0:
            factor = A[i][c] % mod
            A[i] = [(A[i][j] - factor * A[r][j]) % mod for j in range(cols + 1)]

    pivot_cols.append(c)
    r += 1

flag_nums = [0] * n
for i, c in enumerate(pivot_cols):
    flag_nums[c] = A[i][-1] % mod

flag = bytes(flag_nums).decode()
print(flag)
