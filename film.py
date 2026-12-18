import skia as s, numpy as np, sys, os
from math import *
from functools import lru_cache as cache

F = s.Font(s.Typeface.MakeFromFile("serif.otf"), 1000)
K, W, R, G, P, V, B, L = [
    int("ff" + x, 16)
    for x in "14111c fff7ef f32623 baff00 ffcee2 302057 fe3989 b69aff".split()
]


def alpha(k, a):
    return k & 0xFFFFFF | int(255 * sat(a)) << 24


def sat(x):
    return min(1, max(0, x))


def smooth(x):
    return sat(x) ** 2 * (3 - 2 * sat(x))


def paint(k, w=0):
    return s.Paint(
        Color=k,
        AntiAlias=True,
        Style=s.Paint.kStroke_Style if w else s.Paint.kFill_Style,
        StrokeWidth=w,
    )


def box(x, y, w, h, k, d=0):
    c.drawRect(s.Rect.MakeXYWH(x, y, w, h), paint(k, d))


def line(x, y, X, Y, k, w=1):
    c.drawLine(x, y, X, Y, paint(k, w))


def dot(x, y, r, k, w=0):
    c.drawCircle(x, y, r, paint(k, w))


def at(x, y, a=0, z=1):
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(z, z)


def clip(x, y, w, h):
    c.save()
    c.clipRect(s.Rect.MakeXYWH(x, y, w, h))


@cache(None)
def path(txt):
    p = s.Path()
    x = 0
    for i in F.textToGlyphs(txt):
        q = F.getPath(i)
        if q:
            p.addPath(q, x, 0)
        x += F.getWidths([i])[0]
    b = p.computeTightBounds()
    p.offset(-b.centerX(), -b.centerY())
    p.transform(s.Matrix.Scale(1000 / max(1, b.width()), 1000 / max(1, b.height())))
    return p


def ty(txt, x, y, w, h, k, a=0, d=0):
    at(x, y, a)
    c.scale(w / 1000, h / 1000)
    c.drawPath(path(txt), paint(k, d * 1000 / h))
    c.restore()


def vert(txt, x, y, h, k, w=None):
    for i, l in enumerate(txt):
        ty(l, x, y + (i - (len(txt) - 1) / 2) * h, w or h * 0.87, h * 0.87, k)


def cross(x, y, r, k, w=2):
    for i in [-1, 1]:
        line(x - r, y - r * i, x + r, y + r * i, k, w)


def grid(k, num):
    for x in [44, 1556]:
        for y in [44, 856]:
            dot(x, y, 11, k, 1)
            line(x - 19, y, x + 19, y, k)
            line(x, y - 19, x, y + 19, k)
    ty("T Y P O G R A P H I C    /    O V E R D O S E", 225, 44, 290, 13, k)
    ty("処 方 箋     " + num + "     ×     1 9 2", 1415, 858, 210, 16, k)


def screen(x, y, w, h, k):
    clip(x, y, w, h)
    c.drawPaint(s.Paint(Shader=halftone, Color=k, Alphaf=((k >> 24) / 255)))
    c.restore()


tile = s.Surface(10, 10)
tile.getCanvas().clear(0)
tile.getCanvas().drawCircle(5, 5, 2, s.Paint(Color=K, AntiAlias=True))
halftone = tile.makeImageSnapshot().makeShader(s.TileMode.kRepeat, s.TileMode.kRepeat)


def portrait(x, y, z, a=0, pal=(V, W, B), m=0, g=0, e=None, word="", mouth=0):
    if e == None:
        e = 1 - max(
            max(0, 1 - abs(t - v) * 10)
            for v in (6.5, 11, 17, 22.3, 26, 31.5, 40.2, 50, 64, 106, 129, 139.2)
        )
    at(x, y + 4 * sin(t * 3) * z, a, z)
    girl(c, t, *pal, eye=e, mood=m, gaze=g, mouth=mouth)
    if word and e > 0.4:
        for i in [-80, 80]:
            ty(word, i + 12 * g, 0, 26, 26 * e, pal[1])
    c.restore()


def intro():
    c.clear(W)
    if t < 7.5:
        u = smooth(t / 8)
        z = 11 - 7.8 * u
        e = smooth((t - 1.1) / 1.85) * (1 - sat(1 - abs(t - 6.5) * 10))
        dot(800, 450, 600, P)
        portrait(
            800 + 80 * z * (1 - u),
            450,
            z,
            -7 + 6 * u,
            (V, W, B),
            0,
            sin(t) * 0.35,
            e,
            "私" if t > 3.125 else "",
        )
        if t > 4:
            vert("正常", 1470, 450, 52, V)
    elif t < 12.5:
        u = t - 7.5
        dot(1090, 450, 360 + u * 10, P)
        screen(920, 0, 440, 900, alpha(K, 0.35))
        ty("私", 478, 440, 565, 647, P, -5)
        portrait(1040, 365, 1.55 + 0.04 * u, 4 - u * 2, m=0.3, g=-0.65)
        vert("はじめて", 380, 405, 39, V)
        vert("君を呼んだ", 310, 483, 39, V)
        line(437, 450, 810 + 80 * u, 450, B, 2)
        cross(437, 450, 9, B)
    else:
        u = t - 12.5
        c.clear(P)
        for i, ch in enumerate("文字過敏症"):
            y = 450 + (-1) ** i * (
                32 + 315 * (1 - smooth((u - i * 0.23) * 2)) + 10 * sin(u + i)
            )
            ty(ch, 160 + 320 * i, y, 332, 582, V)
        screen(0, 620, 1600, 180, alpha(K, 0.32))
        portrait(818, 300, 0.99 + 0.06 * u, -6 + u, m=-0.2, g=0.35, word="君")
        box(0, 655, 1600, 66, W)
        ty("T Y P O G R A P H I C     O V E R D O S E", 800, 688, 1290, 38, V)
        dot(1488, 590, 48, B, 14)
    grid(V, "01")


def sweet():
    u = t - 20
    j = int(u / 5)
    v = u % 5
    f = v / 5
    c.clear([P, L, W, P, L][j])
    at(800, 450, -7 + 2 * sin(u))
    if j == 0:
        for i in [-1, 1]:
            ty("甘い錯覚", i * (380 - 90 * f), i * 270, 1880, 490, V)
        dot(0, 0, 396, W)
        screen(-350, -350, 700, 700, alpha(K, 0.34))
        portrait(
            0,
            -136,
            1.23 + 0.27 * f,
            10 * sin(v * 1.8),
            m=1,
            g=sin(v * 3),
            mouth=0.45 * abs(sin(5 * v)),
        )
        for i in [-1, 1]:
            x = i * 490
            y = i * 88 + 50 * sin(v * 4 + i)
            dot(x, y, 140, B)
            dot(x, y, 128, W)
            ty("好き"[int(i > 0)], x, y, 166, 165, V)
    elif j == 1:
        for i in range(3):
            x = (i - 1) * 546
            y = 900 * (1 - smooth((v - i * 0.3125) * 3)) * (-1) ** i
            clip(x - 260, y - 620, 520, 1240)
            box(x - 260, y - 620, 520, 1240, [W, P, B][i])
            vert("大丈夫", x, y - 100, 330, [L, B, P][i], 500)
            portrait(
                x + (-1) ** i * 50 * sin(v),
                y + [-180, 0, 60][i],
                [1.45, 3.5, 1.86][i],
                8 - i * 8,
                m=1 - i,
                g=cos(v + i),
            )
            box(x - 260, y - 620, 520, 1240, V, 14)
            c.restore()
            dot(x, 260, 82, V)
            ty("大丈夫"[i], x, 260, 100, 106, W)
    elif j == 2:
        dot(-370, 0, 520, L)
        portrait(-422, -118, 2.12 + 0.34 * f, 11, m=1 - f * 2, g=0.74)
        for i, ch in enumerate("うれしい"):
            x = 146 + i * 165
            y = -137 + sin(v * 4 + i) * 50
            ty(ch, x, y, 176, 306, V)
            cross(x, y, 86 * smooth(3 * (v - 2 - i * 0.3)), B, 12)
        ty("かなしい", 370, 153, 530, 108, B, 0, 2 if v < 2.5 else 0)
    elif j == 3:
        for i in range(-3, 4):
            ty(
                "好き嫌い好き嫌い",
                sin(v * 0.9 + i) * 340,
                i * 188,
                2240,
                192,
                [V, B][i % 2],
            )
        box(-323, -600, 646, 1200, W)
        screen(-323, -600, 646, 1200, alpha(K, 0.45))
        portrait(0, -110, 1.45 + 0.38 * f, 6, m=-0.8, g=-0.4, word="嫌")
        box(-414, 55, 828, 99, V)
        ty("だ い す き 。", 0, 105, 582, 62, W)
    else:
        ty("嘘", 0, 0, 1600, 1100, V)
        portrait(0, -30, 2.2 + f * 2, 6, m=-1, g=sin(v * 3) * 0.5, word="嘘")
        for i in range(7):
            y = (i - 3) * 151
            x = (-1) ** i * 1440 * (1 - smooth((v - i * 0.45) * 1.2))
            box(x - 1110, y - 69, 2220, 138, B if i % 2 else V)
            ty("ほんとうのことは言えない", x, y, 1900, 130, W)
    c.restore()
    grid(V, "02")
    if t >= 44.375:
        c.clear(W)
        ty("嘘", 800, 450, 72, 73, R)


def broadside(bg, fg, v):
    c.clear(bg)
    for i, l in enumerate(
        ["愛情", "過敏症", "言葉", "不確定", "自己", "否定", "君へ", "無意味"]
    ):
        x = (i % 4) * 400
        y = i // 4 * 450
        clip(x + 6, y + 6, 388, 438)
        ty(l, x + 195, y + 219 + 22 * sin(v + i), 407, 474, fg)
        ty("言語感覚の異常", x + 190, y + 225, 318, 320, alpha(bg, 0.7), -37, 1.6)
        c.restore()


def red():
    u = t - 45
    j = int(u / 5)
    v = u % 5
    b = int(v * 3.2)
    f = v / 5
    h = (v * 3.2) % 1
    a = (K, W, R)
    c.clear(R)
    if j == 0:
        broadside(R, K, v)
        at(800, 450, -16 + f * 13)
        for i in [-1, 1]:
            ty(
                "君の声" if i < 0 else "私の声",
                i * (740 - 300 * f),
                -i * 214,
                850,
                317,
                W,
            )
        box(-268, -680, 536, 1360, R)
        portrait(0, -120, 1.53 + 0.39 * f, 7, a, -1, 0, word="嘘")
        for i, ch in enumerate("言語暴走"):
            x = (-1) ** i * (320 + 855 * (1 - smooth((v - i * 0.625) * 5)))
            y = (-1 if i < 2 else 1) * 216
            ty(ch, x + 8, y - 5, 455, 463, W)
            ty(ch, x, y, 455, 463, K)
        c.restore()
    elif j == 1:
        c.clear(K)
        for i in range(5):
            x = i * 320
            clip(x, 0, 320, 900)
            y = 450 + sin(v * 3 + i) * 175 * (
                1 - smooth((v % 1.25 - 0.73) * 2)
            ) * smooth((v % 1.25) * 6)
            ty("言葉の重力"[i], x + 160, y, 414, 1070, R)
            portrait(785, y - 50, 2.38, 0, a, -1, sin(v), word="愛")
            box(x, 0, 10, 900, K)
            c.restore()
        ty("飲み込んで", 800, 450, 1430, 404, W, -15, 3)
    elif j == 2:
        ty("嫌", 800, 450, 1580 + 600 * f, 1100, K)
        portrait(800, 335, 1.64, -8, a, -1, 0, mouth=0.6 * abs(sin(10 * v)))
        at(800, 450, 18 - 37 * f)
        for i in range(8):
            x = (-1) ** i * (1 - smooth((v - i * 0.45) * 2)) * 2050
            y = (i - 4) * 132
            box(x - 1100, y, 2200, 125, K)
            ty("言えない言えない言えない", x, y + 62, 2110, 116, W if i == 4 else R)
        c.restore()
    elif j == 3:
        c.clear(K)
        for i in range(2):
            x = 800 * i
            clip(x, 0, 800, 900)
            if i:
                box(x, 0, 800, 900, W)
            ty("私君"[i], x + 399, 450, 810, 912, R)
            portrait(
                x + 408,
                390 + 200 * cos(pi * f + i * pi),
                2.05,
                (-1) ** i * 13,
                (W, K, R) if i else a,
                -1,
                1 - 2 * i,
                word="無",
            )
            c.restore()
        box(734, 0, 132, 900, R)
        vert("どちらが本物", 800, 450, 140, K)
    elif j == 4:
        broadside(K, R, v)
        at(800, 450, -11)
        for i in range(3):
            clip(-1050, i * 285 - 427, 2100, 278)
            portrait(
                -200 + 300 * sin(v * 2 + i), 300 - i * 182, 4, 0, a, -1, -0.6, word="嫌"
            )
            c.restore()
        ty("嘘愛嫌無"[b // 4], 415, 0, 760, 877, W, 9)
        c.restore()
    else:
        z = 1 + 6 * (1 - smooth(f))
        ty("言", 800, 450, 860 * z, 860 * z, K)
        if v < 4:
            clip(0, 450 - 360 * (1 - smooth(v / 4)), 1600, 720 * (1 - smooth(v / 4)))
            box(0, 0, 1600, 900, W)
            portrait(800, 440, 3 + v, -3, a, -1, 0, word="言")
            c.restore()
    if j in (0, 2, 4) and v >= 4.375:
        clip(0, 245, 1600, 410)
        box(0, 245, 1600, 410, R)
        ty(
            ["発声", "拒絶", "窒息", "分裂", "沈黙"][j],
            800,
            450,
            1440 + 200 * smooth((v - 4.375) * 2),
            435,
            K,
        )
        line(0, 450, 1600, 450, W, 3)
        c.restore()
    if j != 5:
        grid(W, "03")


@cache(None)
def pieces(ch):
    out = []
    for i in range(7):
        for j in range(5):
            x = j * 200 - 500
            y = i * 144 - 505
            q = s.Path()
            q.addPoly(
                [
                    (x - 60 - 80 * (j == 0), y),
                    (x + 140 + 80 * (j == 4), y),
                    (x + 260 + 80 * (j == 4), y + 144),
                    (x + 60 - 80 * (j == 0), y + 144),
                ],
                True,
            )
            p = s.Op(path(ch), q, s.PathOp.kIntersect_PathOp)
            if not p.isEmpty():
                out.append((p, x + 100, y + 72))
    return out


def breaktype(ch, x, y, z, k, f, spin):
    if f < 0.001:
        return ty(ch, x, y, z * 1000, z * 1000, k, spin)
    at(x, y, spin, z)
    for i, (p, X, Y) in enumerate(pieces(ch)):
        at(
            X + f * (X * 1.6 + 290 * sin(i * 32)),
            Y + f * (Y * 1.8 + 325 * cos(i * 17)),
            f * 165 * sin(i),
        )
        c.translate(-X, -Y)
        c.drawPath(p, paint(k))
        c.restore()
    c.restore()


def acid():
    u = t - 100
    j = int(u / 5)
    v = u % 5
    f = v / 5
    a = (K, W, G)
    c.clear(G)
    if j == 0:
        q = smooth(v / 2.6)
        portrait(800, 370, 1.9 * q + 0.00001, -12 + q * 15, a, -1, 0.6, word="愛")
        breaktype("愛", 800, 450, 0.86, K, q * (1 - 0.67 * smooth((v - 3) / 2)), q * 40)
    elif j == 1:
        c.clear(K)
        for i in range(3):
            at(270 + 530 * i, 450, -8)
            clip(-258, -600, 516, 1200)
            box(-258, -600, 516, 1200, [W, G, W][i])
            portrait(
                0,
                [-113, 0, 210][i],
                1.88 + i * 0.66,
                8,
                a,
                -1,
                sin(v * 3 + i),
                word="無",
            )
            c.restore()
            c.restore()
        breaktype("嫌", 800, 450, 1.3, G, 0.15 + 0.57 * abs(sin(v * 1.35)), v * -17)
    elif j == 2:
        broadside(K, G, v)
        portrait(800, 350, 1.92, 8, (W, K, G), -1, 0, word="君")
        for i in [-1, 1]:
            breaktype(
                "私" if i < 0 else "君",
                800 + i * 494,
                450,
                0.71,
                W,
                0.48 * abs(sin(v * 1.27)),
                i * (15 - 32 * f),
            )
    elif j == 3:
        c.clear(W)
        dot(800, 450, 315 + f * 112, G)
        portrait(
            800, 358, 1.5 + 0.41 * f, 0, a, -0.7, 0, smooth((v - 2) / 1.4), mouth=0.3
        )
        for i in [-1, 1]:
            vert("声を" if i > 0 else "返して", 800 + i * 470, 450, 53, K)
    elif j == 4:
        ty("意味崩壊", 800, 450, 1660, 1000, K)
        portrait(800, 405, 3.9, -12 + 22 * f, (K, G, W), -1, sin(v * 2), word="無")
        c.save()
        c.clipPath(
            transformed(
                ["無", "私", "愛", "無"][int(v / 0.625) // 2],
                800 + 86 * sin(v * 3),
                450,
                1410 + 240 * cos(v * 2.5),
                904,
                -6 + 12 * sin(v * 2),
            )
        )
        box(0, 0, 1600, 900, K)
        portrait(800, 405, 3.9, -12 + 22 * f, (W, K, G), -1, sin(v * 2), word="無")
        c.restore()
    elif j == 5:
        c.clear(K)
        at(800, 450, -15)
        for i in range(-3, 4):
            ty(
                "言葉にならない",
                sin(v * 2 + i) * 540,
                174 * i,
                2450,
                167,
                G,
                0,
                2 if i % 2 else 0,
            )
        c.restore()
        portrait(800, 301, 1.36 + 0.48 * f, 8, (K, W, G), -1, 0, word="無", mouth=0.65)
        for i in range(2):
            breaktype(
                "愛嘘"[i],
                800,
                450,
                1.1,
                [K, W][i],
                0.27 + 0.48 * abs(cos(v + i)),
                (-1) ** i * v * 40,
            )
    else:
        q = smooth(v / 4)
        c.clear(W if v >= 4 else G)
        if v < 4:
            portrait(800, 430, 5 - q * 3, 0, a, -1, 0, 1 - q, word="無")
            breaktype("無", 800, 450, 1.06, K, 1.2 * (1 - q), -91 * (1 - q))
        else:
            ty("無", 800, 450, 80 * (1 - smooth(v - 4)) + 0.01, 80, K)
    if j not in [0, 3, 6]:
        grid(W, "05")


def transformed(l, x, y, w, h, a):
    p = s.Path(path(l))
    p.transform(s.Matrix.Scale(w / 1000, h / 1000))
    p.transform(s.Matrix.RotateDeg(a))
    p.offset(x, y)
    return p


def outro():
    c.clear(W)
    v = t - 135
    if v < 9:
        f = smooth(v / 9)
        portrait(
            800,
            414 - 108 * f,
            3.1 - 1.7 * f,
            4 * f,
            (V, W, B),
            -0.6 + 1.37 * f,
            0,
            smooth((v - 1) / 2) * (1 - smooth((v - 6) / 1.4)),
        )
        box(0, 0, 1600, 900, alpha(W, smooth((v - 7) / 2)))
    else:
        f = smooth((v - 9) / 1.2) * (1 - smooth(v - 14))
        ty("言葉にならない、君への気持ち。", 800, 420, 722, 41, alpha(V, f))
        ty(
            "「无法化作言语的，属于你的一份心意。」",
            800,
            502,
            509,
            23,
            alpha(V, f * 0.72),
        )


from girl import girl

if __name__ == "__main__":
    from maze import maze

    w, fps, start, end = map(int, sys.argv[1:5])
    ht = w * 9 // 16
    data = np.empty((ht, w, 4), np.uint8)
    surf = s.Surface(data, colorType=s.kBGRA_8888_ColorType)
    c = surf.getCanvas()
    c.scale(w / 1600, w / 1600)
    for n in range(start * fps, end * fps):
        t = n / fps
        if n % fps == 0:
            print(t, file=sys.stderr)
        if 75 <= t < 100:
            maze(c, t)
        else:
            (
                intro
                if t < 20
                else sweet if t < 45 else red if t < 75 else acid if t < 135 else outro
            )()
        sys.stdout.buffer.write(data)
