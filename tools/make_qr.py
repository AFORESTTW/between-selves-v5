"""
產生首頁的 QR code：qr/
用法（在專案根目錄）：py tools/make_qr.py [網址]
需要：segno、Pillow（py -m pip install --user segno Pillow）

會產生：
  qr/home.png、qr/home.svg   標準黑白版（最穩，備用）
  qr/home-A-grain.png         A｜雜訊顆粒方塊（淺底深點）
  qr/home-B-ink.png           B｜中央長體「我」＋墨流暗色漸層（淺底）
  qr/home-C-glitch.png        C｜故障切片＋「我之間 / SCAN TO LISTEN」（黑底亮點，反白）

規則：三個定位大方框、對齊小方框、計時線、格式資訊都不加效果；
效果只放在資料方塊上，裝飾多的用最高容錯 H。
最後會「模擬掃描」：在每格中心取樣（含偏移、縮小模糊），
算出每個區塊錯了幾個字、能容忍幾個，全部要在容忍範圍內。
"""
import sys, pathlib
import numpy as np
import segno
from segno import consts as K
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "qr"
OUT.mkdir(exist_ok=True)
URL = sys.argv[1] if len(sys.argv) > 1 else "https://aforesttw.github.io/between-selves-v5/"
M = 32           # 每一格幾 px（約 10 公分寬印 300dpi 夠用）
QZ = 4           # 四周留白（格）
SERIF = "C:/Windows/Fonts/NotoSerifTC-VF.ttf"   # 思源宋體（可變字重）
MONO = "C:/Windows/Fonts/consolab.ttf"

CYAN, MAG, LIME = (0, 255, 236), (255, 46, 214), (214, 255, 40)
PAPER, INK, NIGHT, WHITE = (238, 235, 229), (14, 14, 18), (6, 6, 9), (236, 233, 226)
LUMA = np.array([.2126, .7152, .0722], np.float32)

# 版本-容錯 → (區塊數, 每塊資料字數, 每塊校正字數)
BLOCKS = {"4-Q": (2, 24, 26), "4-H": (4, 9, 16), "6-H": (4, 15, 28), "6-Q": (4, 19, 24)}


# ---------- 小工具 ----------
def make(level):
    q = segno.make(URL, error=level, micro=False)
    dark = np.array([list(r) for r in q.matrix], bool)
    types = np.array([list(r) for r in q.matrix_iter(scale=1, border=0, verbose=True)])
    data = np.isin(types, [K.TYPE_DATA_DARK, K.TYPE_DATA_LIGHT])
    n = dark.shape[0]
    data[8, n - 9] = True    # segno 把這格標成格式資訊，照規格其實是資料格（解碼驗證過）
    return q, n, dark, data


def grain(h, w, rng, cell=2, amount=1.0):
    """跟標題 grain.png 同樣分布的顆粒（1 = 不透明）；amount 越小顆粒越淡"""
    gh, gw = h // cell + 1, w // cell + 1
    p = rng.random((gh, gw))
    a = np.where(p < .68, rng.uniform(.91, 1, (gh, gw)),
                 np.where(p < .94, rng.uniform(.65, .91, (gh, gw)), rng.uniform(.24, .59, (gh, gw))))
    a = 1 - (1 - a) * amount
    return np.repeat(np.repeat(a, cell, 0), cell, 1)[:h, :w].astype(np.float32)


def paint(cv, a, color):
    a = a[..., None]
    cv *= 1 - a
    cv += a * np.array(color, np.float32)


def shift(a, dx, dy):
    out = np.zeros_like(a)
    h, w = a.shape[:2]
    out[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = \
        a[max(-dy, 0):h - max(dy, 0), max(-dx, 0):w - max(dx, 0)]
    return out


def to_px(grid, off, size):
    """格子（n×n）→ 像素遮罩，放在畫布 (off, off)"""
    big = np.kron(grid.astype(np.float32), np.ones((M, M), np.float32))
    out = np.zeros(size, np.float32)
    out[off:off + big.shape[0], off:off + big.shape[1]] = big
    return out


def region_ok(data, r0, r1, c0, c1):
    return data[r0:r1, c0:c1].all()


def tall_text(text, height, path, weight=None, track=.06, sx=.82, sy=1.22):
    """長體字遮罩（寬 0.82、高 1.22，跟網頁標題一樣），回傳 (遮罩 0~1, em px)"""
    F = 360
    f = ImageFont.truetype(path, F)
    if weight:
        f.set_variation_by_axes([weight])
    adv = [f.getlength(ch) for ch in text]
    im = Image.new("L", (int(sum(adv) + track * F * len(text) + F), int(F * 1.8)), 0)
    d, x = ImageDraw.Draw(im), F * .3
    for ch, a in zip(text, adv):
        d.text((x, F * .3), ch, font=f, fill=255)
        x += a + track * F
    im = im.crop(im.getbbox())
    w, h = im.size
    nw = max(1, round(w * (sx / sy) * height / h))
    return np.asarray(im.resize((nw, height), Image.LANCZOS), np.float32) / 255, F * height / h


def put_title(cv, mask, x, y, em, main, rng, fringe=1.0):
    """標題的雷射色邊＋顆粒（對應網頁 .press 的 text-shadow）"""
    h, w = mask.shape

    def place(a, dx, dy, color, alpha):
        layer = np.zeros(cv.shape[:2], np.float32)
        X, Y = int(round(x + dx)), int(round(y + dy))
        layer[Y:Y + h, X:X + w] = a
        paint(cv, layer * alpha, color)
    place(mask, .07 * em, -.06 * em, (110, 10, 40), .5 * fringe)
    place(mask, -.03 * em, 0, CYAN, .82 * fringe)
    place(mask, .03 * em, .012 * em, MAG, .78 * fringe)
    place(mask, 0, -.024 * em, LIME, .55 * fringe)
    place(mask * grain(h, w, rng), 0, 0, main, 1)


def spaced_text(text, size, path, track=.3):
    f = ImageFont.truetype(path, size)
    adv = [f.getlength(ch) for ch in text]
    im = Image.new("L", (int(sum(adv) + track * size * len(text) + size), int(size * 2)), 0)
    d, x = ImageDraw.Draw(im), size * .2
    for ch, a in zip(text, adv):
        d.text((x, size * .3), ch, font=f, fill=255)
        x += a + track * size
    im = im.crop(im.getbbox())
    return np.asarray(im, np.float32) / 255


def move_strip(cv, bg, y0, y1, x0, x1, dx):
    """把一條橫帶整段往旁邊錯開 dx px（空出來的地方補回底色）"""
    strip = cv[y0:y1, x0:x1].copy()
    cv[y0:y1, x0:x1] = bg[y0:y1, x0:x1]
    X0, X1 = x0 + dx, x1 + dx
    s0, s1 = max(0, -X0), strip.shape[1] - max(0, X1 - cv.shape[1])
    cv[y0:y1, max(X0, 0):min(X1, cv.shape[1])] = strip[:, s0:s1]


def save(cv, name):
    p = OUT / name
    Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8)).save(p, optimize=True)
    return p


# ---------- A｜雜訊顆粒方塊 ----------
def style_a():
    q, n, dark, data = make("q")
    S = (n + 2 * QZ) * M
    rng = np.random.default_rng(1224)
    cv = np.empty((S, S, 3), np.float32)
    cv[:] = PAPER
    cv += rng.normal(0, 3, (S, S, 1))
    bg = cv.copy()
    off = QZ * M

    # 零星幾群暗點帶雷射色錯位邊
    sel = np.zeros_like(dark)
    for _ in range(9):
        while True:
            r, c = rng.integers(9, n - 9), rng.integers(9, n - 2)
            hh, ww = rng.integers(1, 3), rng.integers(2, 6)
            if region_ok(data, r, r + hh, c, c + ww):
                break
        sel[r:r + hh, c:c + ww] = True
    fr = to_px(sel & dark, off, (S, S))
    s = int(.17 * M)
    paint(cv, shift(fr, -s, 0) * .9, CYAN)
    paint(cv, shift(fr, s, int(.05 * M)) * .85, MAG)

    # 方塊：資料格帶顆粒，功能圖形（定位角等）保持實心
    px = to_px(dark, off, (S, S))
    prot = to_px(~data, off, (S, S))
    a = np.where(prot > 0, px, px * grain(S, S, rng, amount=.6))
    paint(cv, a, INK)

    # 雜訊方框：一小段錯開 0.2 格，暗點變深紫、亮處變淡青
    for _ in range(5):
        while True:
            r, c = rng.integers(9, n - 9), rng.integers(9, n - 6)
            hh, ww = rng.integers(1, 3), rng.integers(3, 7)
            if region_ok(data, r, r + hh, c, min(n, c + ww + 1)):
                break
        y0, y1, x0, x1 = off + r * M, off + (r + hh) * M, off + c * M, off + (c + ww) * M
        move_strip(cv, bg, y0, y1, x0, x1, int(.2 * M) * (1 if rng.random() < .5 else -1))
        reg = cv[y0:y1, x0 - M:x1 + M]
        t = (reg @ LUMA / 255)[..., None]
        reg[:] = np.array((52, 0, 70), np.float32) * (1 - t) + np.array((205, 255, 248), np.float32) * t
    return save(cv, "home-A-grain.png"), q, n, dark, data, off, False


# ---------- B｜中央「我」＋墨流暗色 ----------
def style_b():
    q, n, dark, data = make("h")
    S = (n + 2 * QZ) * M
    rng = np.random.default_rng(615)
    cv = np.empty((S, S, 3), np.float32)
    cv[:] = PAPER
    cv += rng.normal(0, 3, (S, S, 1))
    off = QZ * M

    # 中央挖空 13×13 格（約一成面積），只碰資料格
    k = 13
    h0 = (n - k) // 2
    assert region_ok(data, h0, h0 + k, h0, h0 + k), "中央挖空碰到功能圖形"
    hole = np.zeros_like(dark)
    hole[h0:h0 + k, h0:h0 + k] = True

    # 墨流主視覺 → 壓暗成方塊的顏色
    ink = Image.open(ROOT / "media/ink-base.jpg").convert("RGB")
    w, h = ink.size
    side = min(w, h)
    ink = ink.crop(((w - side) // 2, (h - side) // 2, (w + side) // 2, (h + side) // 2)).resize((n * M, n * M), Image.LANCZOS)
    col = np.asarray(ink, np.float32) * 1.35 + np.array((8, 10, 22), np.float32)
    lum = col @ LUMA
    col *= np.minimum(1, 78 / np.maximum(lum, 1))[..., None]
    full = np.empty((S, S, 3), np.float32)
    full[:] = INK
    full[off:off + n * M, off:off + n * M] = col

    px = to_px(dark & ~hole, off, (S, S))
    prot = to_px(~data, off, (S, S))
    a = np.where(prot > 0, px, px * grain(S, S, rng, amount=.6))
    deep = full * np.minimum(1, 40 / np.maximum(full @ LUMA, 1))[..., None]   # 定位角更深更穩
    color = np.where(prot[..., None] > 0, deep, full)
    a3 = a[..., None]
    cv[:] = cv * (1 - a3) + color * a3

    # 長體「我」
    gh = (k - 2) * M
    mask, em = tall_text("我", gh, SERIF, 700)
    x = off + (h0 + k / 2) * M - mask.shape[1] / 2
    y = off + (h0 + 1) * M
    put_title(cv, mask, x, y, em, INK, rng)
    return save(cv, "home-B-ink.png"), q, n, dark, data, off, False


# ---------- C｜故障切片（黑底亮點） ----------
def style_c():
    q, n, dark, data = make("h")
    W = (n + 2 * QZ) * M
    H = W + 9 * M
    rng = np.random.default_rng(1219)
    cv = np.empty((H, W, 3), np.float32)
    cv[:] = NIGHT
    cv += np.abs(rng.normal(0, 3, (H, W, 1)))
    bg = cv.copy()
    off = QZ * M

    # 每個亮方塊都帶雷射色邊（像標題），中心不受影響
    px = np.zeros((H, W), np.float32)
    px[:W] = to_px(dark, off, (W, W))
    prot = np.zeros((H, W), np.float32)
    prot[:W] = to_px(~data, off, (W, W))
    e = int(.09 * M)
    paint(cv, shift(px, -e, 0) * .8, CYAN)
    paint(cv, shift(px, e, int(e * .4)) * .75, MAG)
    paint(cv, shift(px, 0, -int(e * .7)) * .35, LIME)
    a = np.where(prot > 0, px, px * grain(H, W, rng))
    paint(cv, a, WHITE)

    # 橫向切片錯位（只在第 9 列以後、避開對齊小方框；從第 9 欄開始，不動計時線）
    # 真的位移只有 0.22～0.24 格（掃描才穩），另外疊一層淡淡的彩色殘影在 0.7 格外，看起來錯得更多
    bands = [(11, 1, .24), (17, 2, -.22), (23, 1, .24), (28, 2, .22)]
    for r, hh, f in bands:
        assert region_ok(data, r, r + hh, 9, n), f"切片 {r} 碰到功能圖形"
        y0, y1 = off + r * M, off + (r + hh) * M
        x0, x1 = off + 9 * M, off + n * M
        ghost = (cv[y0:y1, x0:x1] @ LUMA / 255).copy()
        move_strip(cv, bg, y0, y1, x0, x1, int(f * M))
        g = np.zeros((H, W), np.float32)
        gx = x0 + int(np.sign(f) * .7 * M)
        g[y0:y1, gx:gx + ghost.shape[1]] = ghost[:, :W - gx]
        paint(cv, g * .26, MAG if f > 0 else CYAN)
        line = np.zeros((H, W), np.float32)
        line[y0:y0 + 3, off + 9 * M:off + n * M] = 1
        paint(cv, line * .7, CYAN)
        line[:] = 0
        line[y1 - 3:y1, off + 9 * M:off + n * M] = 1
        paint(cv, line * .6, MAG)
    # 一小段「真的錯一格」的硬切片，加一個雷射色雜訊方框
    r, c0, c1 = 20, 14, 27
    assert region_ok(data, r, r + 1, c0 - 1, c1 + 1)
    y0, y1 = off + r * M, off + (r + 1) * M
    move_strip(cv, bg, y0, y1, off + c0 * M, off + c1 * M, M)
    for (r, c, hh, ww, color) in [(13, 24, 2, 5, CYAN), (31, 12, 1, 6, LIME)]:
        assert region_ok(data, r, r + hh, c, c + ww)
        reg = cv[off + r * M:off + (r + hh) * M, off + c * M:off + (c + ww) * M]
        t = (reg @ LUMA / 255)[..., None]
        reg[:] = np.array((12, 0, 20), np.float32) * (1 - t) + np.array(color, np.float32) * t

    # 下方標題：長體「我之間」＋ SCAN TO LISTEN
    mask, em = tall_text("我之間", int(4.6 * M), SERIF, 700, track=.1)
    x, y = (W - mask.shape[1]) / 2, W - int(.6 * M)
    put_title(cv, mask, x, y, em, WHITE, rng)
    # 標題也被切一刀
    yc = int(y + mask.shape[0] * .58)
    move_strip(cv, bg, yc, yc + int(.45 * M), int(x - M), int(x + mask.shape[1] + M), int(.3 * M))
    sub = spaced_text("SCAN TO LISTEN", int(.62 * M), MONO, .42)
    layer = np.zeros((H, W), np.float32)
    sx, sy = (W - sub.shape[1]) // 2, int(y + mask.shape[0] + 1.25 * M)
    layer[sy:sy + sub.shape[0], sx:sx + sub.shape[1]] = sub
    paint(cv, layer * .55, (226, 222, 214))
    return save(cv, "home-C-glitch.png"), q, n, dark, data, off, True


# ---------- 模擬掃描 ----------
def zigzag(n, data):
    pos, c, up = [], n - 1, True
    while c > 0:
        if c == 6:
            c -= 1
        for r in (range(n - 1, -1, -1) if up else range(n)):
            for cc in (c, c - 1):
                if data[r, cc]:
                    pos.append((r, cc))
        up = not up
        c -= 2
    return pos


def otsu(v):
    hist = np.bincount(np.clip(v, 0, 255).astype(int).ravel(), minlength=256).astype(float)
    p = hist / hist.sum()
    w = np.cumsum(p)
    mu = np.cumsum(p * np.arange(256))
    sb = (mu[-1] * w - mu) ** 2 / np.maximum(w * (1 - w), 1e-9)
    return int(np.argmax(sb))


def check(path, q, n, dark, data, off, inverted):
    nb, dpb, epb = BLOCKS[q.designator]
    cap = epb // 2
    lum = np.asarray(Image.open(path).convert("RGB"), np.float32) @ LUMA
    if inverted:
        lum = 255 - lum
    pos = zigzag(n, data)
    ncw = len(pos) // 8
    results = []

    def judge(read):
        func_err = int((read != dark)[~data].sum())
        bad = [any(read[r, c] != dark[r, c] for r, c in pos[i * 8:i * 8 + 8]) for i in range(ncw)]
        per = [0] * nb
        for i, b in enumerate(bad):
            blk = i % nb if i < nb * dpb else (i - nb * dpb) % nb
            per[blk] += b
        return func_err, max(per)

    # 1) 原尺寸：每格中心取 30% 小框平均，含上下左右偏移
    sym = lum[off:off + n * M, off:off + n * M]
    thr = otsu(sym)
    for ox, oy in [(0, 0), (.22, 0), (-.22, 0), (0, .22), (0, -.22), (.18, .18), (-.18, -.18)]:
        read = np.zeros_like(dark)
        h = int(.15 * M)
        for r in range(n):
            for c in range(n):
                cy, cx = off + int((r + .5 + oy) * M), off + int((c + .5 + ox) * M)
                read[r, c] = lum[cy - h:cy + h, cx - h:cx + h].mean() < thr
        results.append(("原尺寸", (ox, oy)) + judge(read))
    # 2) 縮小成每格 5 px 再模糊（像手機離遠一點拍）
    small = Image.fromarray(np.clip(lum, 0, 255).astype(np.uint8))
    f = 5 / M
    small = small.resize((round(lum.shape[1] * f), round(lum.shape[0] * f)), Image.BOX).filter(ImageFilter.GaussianBlur(.9))
    sl = np.asarray(small, np.float32)
    o5 = off * f
    thr = otsu(sl[int(o5):int(o5 + n * 5), int(o5):int(o5 + n * 5)])
    for ox, oy in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]:
        read = np.zeros_like(dark)
        for r in range(n):
            for c in range(n):
                read[r, c] = sl[int(o5 + r * 5 + 2.5) + oy, int(o5 + c * 5 + 2.5) + ox] < thr
        results.append(("縮小模糊", (ox, oy)) + judge(read))
    worst = max(x[3] for x in results)
    func = max(x[2] for x in results)
    ok = worst <= cap and func <= 2
    print(f"  {path.name}：{q.designator}（{n}×{n} 格），{len(results)} 種取樣情況")
    print(f"    最糟的區塊錯 {worst} 個字／最多可救 {cap} 個；定位等功能圖形最多錯 {func} 格 → {'通過' if ok else '❌ 不通過'}")
    return ok


def main():
    print(f"網址：{URL}")
    plain = segno.make(URL, error="q", micro=False)
    plain.save(OUT / "home.png", scale=20, border=4, dark="#111111", light="#ffffff")
    plain.save(OUT / "home.svg", scale=10, border=4, dark="#111111", light="#ffffff")
    print(f"  home.png / home.svg：標準版 {plain.designator}")
    ok = True
    for fn in (style_a, style_b, style_c):
        ok &= check(*fn())
    for p in sorted(OUT.glob("home*")):
        print(f"  {p.name:22s} {p.stat().st_size / 1024:7.0f} KB")
    print("全部通過模擬掃描。仍要印出來用 iPhone 相機、Android 相機、LINE 實測。" if ok else "有沒通過的，要調整！")


if __name__ == "__main__":
    main()
