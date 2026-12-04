"""Pure-Python QR Code generator for Kiroween invitations.

ISO/IEC 18004, Byte mode, error-correction level L, versions 1-10
(up to 271 UTF-8 bytes). Zero third-party dependencies so SVG, PNG,
and live Tkinter previews render a real, scannable QR code offline.
"""

_GF_EXP = [0] * 512
_GF_LOG = [0] * 256
_x = 1
for _i in range(255):
    _GF_EXP[_i] = _x
    _GF_LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _GF_EXP[_i] = _GF_EXP[_i - 255]


def _gf_mul(a, b):
    if a == 0 or b == 0:
        return 0
    return _GF_EXP[_GF_LOG[a] + _GF_LOG[b]]


def _rs_generator_poly(degree):
    poly = [1]
    for i in range(degree):
        nxt = [0] * (len(poly) + 1)
        factor = _GF_EXP[i]
        for j, coef in enumerate(poly):
            nxt[j] ^= coef
            nxt[j + 1] ^= _gf_mul(coef, factor)
        poly = nxt
    return poly


def _rs_encode(data_bytes, ecc_len):
    gen = _rs_generator_poly(ecc_len)
    rem = list(data_bytes) + [0] * ecc_len
    for i in range(len(data_bytes)):
        coef = rem[i]
        if coef:
            for j in range(1, len(gen)):
                rem[i + j] ^= _gf_mul(gen[j], coef)
    return rem[len(data_bytes):]


_QR_SPECS_L = [
    (1, 26, 7, ((1, 19),), []),
    (2, 44, 10, ((1, 34),), [6, 18]),
    (3, 70, 15, ((1, 55),), [6, 22]),
    (4, 100, 20, ((1, 80),), [6, 26]),
    (5, 134, 26, ((1, 108),), [6, 30]),
    (6, 172, 18, ((2, 68),), [6, 34]),
    (7, 196, 20, ((2, 78),), [6, 22, 38]),
    (8, 242, 24, ((2, 97),), [6, 24, 42]),
    (9, 292, 30, ((2, 116),), [6, 26, 46]),
    (10, 346, 18, ((2, 68), (2, 69)), [6, 28, 50]),
]

QR_MAX_BYTES = 271

_QR_FORMAT_INFO_L = [0x77C4, 0x72F3, 0x7DAA, 0x789D, 0x662F, 0x6318, 0x6C41, 0x6976]
_QR_VERSION_INFO = {7: 0x07C94, 8: 0x085BC, 9: 0x09A99, 10: 0x0A4D3}

_MASKS = [
    lambda r, c: (r + c) % 2 == 0,
    lambda r, c: r % 2 == 0,
    lambda r, c: c % 3 == 0,
    lambda r, c: (r + c) % 3 == 0,
    lambda r, c: (r // 2 + c // 3) % 2 == 0,
    lambda r, c: (r * c) % 2 + (r * c) % 3 == 0,
    lambda r, c: ((r * c) % 2 + (r * c) % 3) % 2 == 0,
    lambda r, c: ((r + c) % 2 + (r * c) % 3) % 2 == 0,
]


def check_qr_capacity(text):
    """Return ``(fits, byte_len, max_bytes)`` for Byte-mode ECC-L encoding."""
    cleaned = (text or "").strip()
    byte_len = len(cleaned.encode("utf-8"))
    return (0 < byte_len <= QR_MAX_BYTES), byte_len, QR_MAX_BYTES


def _pick_spec(payload_len):
    for spec in _QR_SPECS_L:
        version, _total, _ecc, groups, _align = spec
        data_cap = sum(n * d for n, d in groups)
        overhead = 2 if version <= 9 else 3
        if payload_len + overhead <= data_cap:
            return spec
    return None


def _penalty(grid):
    n = len(grid)
    score = 0
    finder_a = "10111010000"
    finder_b = "00001011101"
    columns = [[grid[r][c] for r in range(n)] for c in range(n)]
    for lines in (grid, columns):
        for line in lines:
            run = 1
            for i in range(1, n):
                if line[i] == line[i - 1]:
                    run += 1
                    if run == 5:
                        score += 3
                    elif run > 5:
                        score += 1
                else:
                    run = 1
            bits = "".join("1" if v else "0" for v in line)
            for pattern in (finder_a, finder_b):
                start = bits.find(pattern)
                while start != -1:
                    score += 40
                    start = bits.find(pattern, start + 1)
    for r in range(n - 1):
        for c in range(n - 1):
            v = grid[r][c]
            if v == grid[r][c + 1] == grid[r + 1][c] == grid[r + 1][c + 1]:
                score += 3
    dark = sum(1 for row in grid for v in row if v)
    total = n * n
    score += (max(0, -(-abs(dark * 20 - total * 10) // total) - 1)) * 10
    return score


def generate_qr_matrix(text):
    """Return a square list-of-lists of booleans (True = dark) or ``None``."""
    cleaned = (text or "").strip()
    if not cleaned:
        return None
    payload = cleaned.encode("utf-8")
    spec = _pick_spec(len(payload))
    if spec is None:
        return None
    version, _total, ecc_cw, groups, align_centers = spec
    data_cap = sum(n * d for n, d in groups)

    bits = []

    def push(val, count):
        for shift in range(count - 1, -1, -1):
            bits.append((val >> shift) & 1)

    push(0b0100, 4)
    push(len(payload), 8 if version <= 9 else 16)
    for byte in payload:
        push(byte, 8)
    push(0, min(4, data_cap * 8 - len(bits)))
    while len(bits) % 8:
        bits.append(0)
    data_cw = [int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits), 8)]
    pad = (0xEC, 0x11)
    i = 0
    while len(data_cw) < data_cap:
        data_cw.append(pad[i % 2])
        i += 1

    data_blocks, ecc_blocks, offset = [], [], 0
    for count, blk_len in groups:
        for _ in range(count):
            blk = data_cw[offset:offset + blk_len]
            offset += blk_len
            data_blocks.append(blk)
            ecc_blocks.append(_rs_encode(blk, ecc_cw))
    interleaved = []
    for i in range(max(len(b) for b in data_blocks)):
        for blk in data_blocks:
            if i < len(blk):
                interleaved.append(blk[i])
    for i in range(ecc_cw):
        for blk in ecc_blocks:
            interleaved.append(blk[i])
    all_bits = [(cw >> s) & 1 for cw in interleaved for s in range(7, -1, -1)]

    size = 17 + version * 4
    modules = [[False] * size for _ in range(size)]
    is_func = [[False] * size for _ in range(size)]

    def set_func(r, c, dark):
        if 0 <= r < size and 0 <= c < size:
            modules[r][c] = dark
            is_func[r][c] = True

    def finder(top, left):
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                dark = (
                    0 <= dr <= 6 and 0 <= dc <= 6
                    and (dr in (0, 6) or dc in (0, 6) or (2 <= dr <= 4 and 2 <= dc <= 4))
                )
                set_func(top + dr, left + dc, dark)

    finder(0, 0)
    finder(0, size - 7)
    finder(size - 7, 0)
    for rc in align_centers:
        for cc in align_centers:
            if is_func[rc][cc]:
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    set_func(rc + dr, cc + dc, max(abs(dr), abs(dc)) != 1)
    for i in range(8, size - 8):
        if not is_func[6][i]:
            set_func(6, i, i % 2 == 0)
        if not is_func[i][6]:
            set_func(i, 6, i % 2 == 0)
    set_func(size - 8, 8, True)
    for i in range(9):
        if i != 6:
            is_func[8][i] = True
            is_func[i][8] = True
    for i in range(8):
        is_func[8][size - 1 - i] = True
        if i < 7:
            is_func[size - 1 - i][8] = True
    if version in _QR_VERSION_INFO:
        vbits = _QR_VERSION_INFO[version]
        for i in range(18):
            bit = bool((vbits >> i) & 1)
            set_func(size - 11 + i % 3, i // 3, bit)
            set_func(i // 3, size - 11 + i % 3, bit)

    bit_idx, upward, col = 0, True, size - 1
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(size - 1, -1, -1) if upward else range(size)
        for row in rows:
            for dc in (0, -1):
                c = col + dc
                if not is_func[row][c] and bit_idx < len(all_bits):
                    modules[row][c] = bool(all_bits[bit_idx])
                    bit_idx += 1
        upward = not upward
        col -= 2

    def apply_format(grid, mask_id):
        fmt = _QR_FORMAT_INFO_L[mask_id]
        bit = lambda i: bool((fmt >> i) & 1)
        for i in range(6):
            grid[i][8] = bit(i)
        grid[7][8] = bit(6)
        grid[8][8] = bit(7)
        grid[8][7] = bit(8)
        for i in range(9, 15):
            grid[8][14 - i] = bit(i)
        for i in range(8):
            grid[8][size - 1 - i] = bit(i)
        for i in range(8, 15):
            grid[size - 15 + i][8] = bit(i)

    best, best_score = None, None
    for mask_id, fn in enumerate(_MASKS):
        cand = [row[:] for row in modules]
        for r in range(size):
            for c in range(size):
                if not is_func[r][c] and fn(r, c):
                    cand[r][c] = not cand[r][c]
        apply_format(cand, mask_id)
        score = _penalty(cand)
        if best_score is None or score < best_score:
            best, best_score = cand, score
    return best


def qr_runs(matrix):
    """Merge horizontal dark modules into ``(row, col, length)`` runs."""
    runs = []
    for r, row in enumerate(matrix):
        c = 0
        n = len(row)
        while c < n:
            if row[c]:
                start = c
                while c < n and row[c]:
                    c += 1
                runs.append((r, start, c - start))
            else:
                c += 1
    return runs
