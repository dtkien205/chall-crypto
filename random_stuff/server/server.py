#!/usr/bin/env python3
import socketserver

ENC = bytes.fromhex("7b601c331deedb7b6e8bc59415b5e5c9264ac0843193788a7887aac0d4bac3ca3f67638d0d262aed4979d09c1ce765b9")
A = 958181900694223
C = 1044984108221161
M = 675709840048419795804542182249
T = 176787694147066159797379
HEX_CT = "6768107b1a357132741539783d6a661b5f3b"

BANNER = f"""Welcome to Pseud0 Random Generator!

enc = {ENC!r}
a = {A}
c = {C}
m = {M}
lcg.next() = {T}
hex_ct = "{HEX_CT}"

Good luck!
"""


class Handler(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.sendall(BANNER.encode())


class ReusableTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True


if __name__ == "__main__":
    with ReusableTCPServer(("0.0.0.0", 1338), Handler) as server:
        server.serve_forever()
