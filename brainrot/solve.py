#!/usr/bin/env python3
from fpylll import IntegerMatrix, LLL, BKZ

PREFIX = "blockChainPTIT{"

outs = [25655763503777127809574173484, 8225698895190455994566939853, 10138657858525287519660632490]

points = [
    0xdeadbeef,
    13371337,
    0xcafebabe,
]

mod1 = int.from_bytes(b"cant_give_you_everything", "big")
mod2 = int.from_bytes(b"only_half!!!", "big")


# =========================
# PARAMETERS
# =========================
N_EQ = 3
N_CHUNKS = 10
CHUNK_SIZE = 4
N_CHARS = N_CHUNKS * CHUNK_SIZE

AVG = 76
BOUND_CHAR = 44
BOUND_K = (mod1 // mod2) >> 1


def bkz_reduce(mat, block_size=40):
    B = IntegerMatrix.from_matrix([[int(x) for x in row] for row in mat])

    LLL.reduction(B)
    BKZ.reduction(B, BKZ.Param(block_size=min(block_size, B.nrows)))

    return [
        [int(B[i, j]) for j in range(B.ncols)]
        for i in range(B.nrows)
    ]


def scale_columns(mat, scales):
    return [
        [int(row[j]) * int(scales[j]) for j in range(len(scales))]
        for row in mat
    ]


def unscale_row(row, scales):
    out = []

    for x, s in zip(row, scales):
        if x % s != 0:
            return None

        out.append(x // s)

    return out


def chunk_constant():
    """
    Constant part of:

        rot8000(block).encode("utf-16")

    when every character is represented as:

        char = AVG + small_offset
    """
    val = 0xfffe0000000000000000

    for j in range(CHUNK_SIZE):
        val += ((AVG + 0x40) * 256 + 0x1f) * ((256 ** 2) ** (3 - j))

    return val


def build_lattice():
    """
    Build the same lattice as the Sage solve:

        L = [[A.T, I],
             [mod1, 0]]

    Column layout after reduction:

        [eq0, eq1, eq2,
         char_offset_0, ..., char_offset_39,
         k0, k1, k2,
         constant]
    """
    n_id = N_CHARS + N_EQ + 1
    basis = []

    const_chunk = chunk_constant()

    # Rows for 40 character-offset variables.
    for g in range(N_CHARS):
        chunk_id = g // CHUNK_SIZE
        pos = g % CHUNK_SIZE

        # Coefficient of this character offset inside the UTF-16 integer.
        char_coef_base = 256 * ((256 ** 2) ** (3 - pos))

        coeffs = [
            char_coef_base * (x ** chunk_id)
            for x in points
        ]

        row = coeffs + [0] * n_id
        row[N_EQ + g] = 1
        basis.append(row)

    # Rows for k variables from the second modulo.
    for i in range(N_EQ):
        coeffs = [0] * N_EQ
        coeffs[i] = -mod2

        row = coeffs + [0] * n_id
        row[N_EQ + N_CHARS + i] = 1
        basis.append(row)

    # Row for the constant term.
    consts = []

    for i, x in enumerate(points):
        total = sum(
            const_chunk * (x ** j)
            for j in range(N_CHUNKS)
        ) - outs[i]

        consts.append(total)

    row = consts + [0] * n_id
    row[N_EQ + N_CHARS + N_EQ] = 1
    basis.append(row)

    # Modulus rows for mod1.
    for i in range(N_EQ):
        row = [0] * (N_EQ + n_id)
        row[i] = mod1
        basis.append(row)

    return basis


def check_inner(inner):
    coeffs = []

    for i in range(0, len(inner), 4):
        block = inner[i:i + 4].decode()
        encoded = "".join(chr(ord(c) + 8000) for c in block).encode("utf-16")
        coeffs.append(int.from_bytes(encoded, "big"))

    for x, out in zip(points, outs):
        y = sum(c * (x ** i) for i, c in enumerate(coeffs)) % mod1
        if y % mod2 != out:
            return False

    return True


def solve():
    basis = build_lattice()

    # Sage used:
    #
    #   ws = diag([1]*3 + [44]*40 + [BOUND_K]*3 + [1])
    #   L /= ws
    #
    # fpylll needs an integer matrix, so multiply every column by a common
    # denominator C / ws[i].
    ws = [1] * N_EQ + [BOUND_CHAR] * N_CHARS + [BOUND_K] * N_EQ + [1]

    C = BOUND_CHAR * BOUND_K
    scales = [C // w for w in ws]

    scaled_basis = scale_columns(basis, scales)
    reduced = bkz_reduce(scaled_basis, block_size=40)

    for row_scaled in reduced:
        row = unscale_row(row_scaled, scales)

        if row is None:
            continue

        if not all(x == 0 for x in row[:N_EQ]):
            continue

        if abs(row[-1]) != 1:
            continue

        signed = [row[-1] * x for x in row]

        try:
            inner = bytes(x + AVG for x in signed[N_EQ:N_EQ + N_CHARS])
        except ValueError:
            continue

        if not all(32 <= x <= 126 for x in inner):
            continue

        if check_inner(inner):
            return PREFIX.encode() + inner + b"}"

    raise RuntimeError("Could not recover flag. Try increasing BKZ block size.")


def main():
    flag = solve()
    print("[+] flag:", flag.decode())


if __name__ == "__main__":
    main()
