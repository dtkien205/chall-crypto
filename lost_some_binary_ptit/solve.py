t = open('Lost_Some_Binary.txt').read().split()
bits = ''.join(b[-1] for b in t)  # lấy LSB mỗi byte
msg  = ''.join(chr(int(bits[i:i+8], 2)) for i in range(0, len(bits), 8))

print("len(bitstream) =", len(bits))
print(msg)
