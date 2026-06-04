from Crypto.Util.number import getPrime, bytes_to_long

p, q = getPrime(512), getPrime(512)
N = p * q
e = 65537

flag = b"blockChainPTIT{????????????????????????}"
print(f"n = {N}")
print(f"e = {e}")
print(f"c = {pow(bytes_to_long(flag), e, N)}")
print(f"leak = {(0x1337 + p + q) ^ ((0x1337 * p * q) & (p | 0x1337137))}")

