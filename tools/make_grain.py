"""
產生標題字的「顆粒」遮罩：media/grain.png
用法（在專案根目錄）：py tools/make_grain.py

白色＋透明度的細雜訊（上下左右可無縫拼接）：
大部分接近不透明，夾雜一些半透明和少量深的小點，
蓋在標題字上會像海報裡「我」字那種帶顆粒的白。
"""
import random, struct, zlib, pathlib

N = 128
random.seed(1224)
alpha = []
for y in range(N):
    row = []
    for x in range(N):
        p = random.random()
        if p < 0.68:
            a = random.randint(232, 255)
        elif p < 0.94:
            a = random.randint(165, 232)
        else:
            a = random.randint(60, 150)
        row.append(a)
    alpha.append(row)

raw = b"".join(b"\x00" + bytes(v for a in row for v in (255, a)) for row in alpha)
def chunk(t, d):
    c = struct.pack(">I", len(d)) + t + d
    return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 4, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
out = pathlib.Path(__file__).resolve().parent.parent / "media/grain.png"
out.write_bytes(png)
print(f"已產生 media/grain.png（{len(png) // 1024} KB）")
