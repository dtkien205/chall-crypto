from M import M

flag = open("flag.txt", "r").read().strip().encode()

n = 64
assert len(flag) == n and flag[:15] == b"blockChainPTIT{" and flag[-1:] == b"}"
mod = 0x10001

result = []

assert len(M) == n
for v in M:
    assert len(v) == n

for i in range(n):
    dot = 0
    for j in range(n):
        dot += M[i][j] * flag[j]
    result.append(dot % mod)

print(result)

'''
This is the encrypted output. Players need to use this result array, together with matrix M and modulo 65537, to solve the linear system and recover the flag.
'''

# [14140, 56542, 61977, 60133, 30471, 32195, 44995, 29262, 46212, 21678, 8903, 59545, 30525, 28288, 56409, 40401, 46928, 49915, 21097, 65536, 42053, 36354, 43245, 42278, 24413, 11965, 37110, 55398, 19383, 46640, 173, 39145, 57122, 60357, 29552, 124, 48314, 1770, 42968, 35123, 32018, 4581, 49412, 48051, 29447, 2105, 60351, 63659, 49440, 8432, 31717, 36544, 43066, 9135, 62145, 17634, 31696, 56963, 20529, 17095, 18304, 54459, 52072, 36047]
