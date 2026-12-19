"""
產生活字印刷的「吃墨不均」遮罩：media/press-mask.png
用法（在專案根目錄）：py tools/make_press_mask.py

白色＋透明度：大部分完全不透明（有墨），
加上大片的淡淡不均（墨色深淺）和零星的小缺口（沒印到的地方）。
上下左右可以無縫拼接，CSS 會把它鋪滿每個標題字。
"""
import random, struct, zlib, pathlib

N = 256          # 圖片邊長
CELL = 32        # 大片不均的格子大小（必須能整除 N，才能無縫）
random.seed(2026)

# 可無縫的 value noise（格點循環）
G = N // CELL
lat = [[random.random() for _ in range(G)] for _ in range(G)]


def smooth(t):
    return t * t * (3 - 2 * t)


def noise(x, y):
    gx, gy = x / CELL, y / CELL
    x0, y0 = int(gx) % G, int(gy) % G
    x1, y1 = (x0 + 1) % G, (y0 + 1) % G
    fx, fy = smooth(gx - int(gx)), smooth(gy - int(gy))
    a = lat[y0][x0] + (lat[y0][x1] - lat[y0][x0]) * fx
    b = lat[y1][x0] + (lat[y1][x1] - lat[y1][x0]) * fx
    return a + (b - a) * fy


alpha = [[255] * N for _ in range(N)]
for y in range(N):
    for x in range(N):
        v = noise(x, y) * 0.65 + noise(x * 2 % N, y * 2 % N) * 0.35
        # 墨色深淺：只有偏低的地方才變淡，最淡約 70%
        if v < 0.42:
            alpha[y][x] = int(255 - (0.42 - v) / 0.42 * 80)

# 小缺口：1～3 px 的小團塊，透明度很低
for _ in range(int(N * N * 0.012)):
    cx, cy, r = random.randrange(N), random.randrange(N), random.choice((1, 1, 1, 2, 2, 3))
    low = random.randint(0, 70)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r and random.random() < 0.85:
                xx, yy = (cx + dx) % N, (cy + dy) % N
                alpha[yy][xx] = min(alpha[yy][xx], low + random.randint(0, 40))

# 寫成 PNG（灰階＋透明度，color type 4）
raw = b"".join(b"\x00" + bytes(v for a in row for v in (255, a)) for row in alpha)
def chunk(t, d):
    c = struct.pack(">I", len(d)) + t + d
    return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 4, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
out = pathlib.Path(__file__).resolve().parent.parent / "media/press-mask.png"
out.write_bytes(png)
print(f"已產生 {out.relative_to(out.parent.parent)}（{len(png) // 1024} KB）")
