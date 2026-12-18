"""Paper city, gates, staircase, orrery, collapse."""

import skia as s
import numpy as np
from math import cos, sin, pi, exp
from functools import lru_cache

K, W, R, G = 0xFF14111C, 0xFFFFF7EF, 0xFFF32623, 0xFFBAFF00
F = s.Font(s.Typeface.MakeFromFile("serif.otf"), 1000)


def smooth(u):
    u = max(0, min(1, u))
    return u * u * (3 - 2 * u)


@lru_cache(None)
def pen(color, w=0):
    p = s.Paint(Color=color, AntiAlias=True)
    if w:
        p.setStyle(s.Paint.kStroke_Style)
        p.setStrokeJoin(s.Paint.kRound_Join)
        p.setStrokeWidth(w)
    return p


@lru_cache(None)
def geom(ch):
    p = F.getPath(F.unicharToGlyph(ord(ch)))
    r = p.computeTightBounds()
    p.transform(
        s.Matrix.MakeAll(
            1 / r.width(),
            0,
            -r.centerX() / r.width(),
            0,
            1 / r.height(),
            -r.centerY() / r.height(),
            0,
            0,
            1,
        )
    )
    pts = []
    edges = []
    for v, ps in p:
        q = np.array([list(a) for a in ps])
        if v == 0:
            st = len(pts)
            pts.append(q[0])
            continue
        if v == 5:
            edges.append((len(pts) - 1, st))
            continue
        if v == 4:
            u = np.linspace(0, 1, 9)[1:, None]
            b = 1 - u
            q = b**3 * q[0] + 3 * b * b * u * q[1] + 3 * b * u * u * q[2] + u**3 * q[3]
        else:
            q = q[-1:]
        for a in q:
            edges.append((len(pts) - 1, len(pts)))
            pts.append(a)
    return p, np.array(pts), np.array(edges).T


def view(x, y, z=0, f=1450):
    # yaw and pitch, then image-plane roll
    a, b = cos(x), sin(x)
    d, e = cos(y), sin(y)
    g, h = cos(z), sin(z)
    return np.array([[f * g, -f * h, 800], [f * h, f * g, 450], [0, 0, 1]]) @ np.array(
        [[d, 0, e], [b * e, a, -b * d], [-a * e, b, a * d]]
    )


def draw(c, ch, V, x, y, z, w, h, dep, col, shade, stroke=0, edge=K, f=1450):
    p, q, (i, j) = geom(ch)
    o = V @ [x, y, z] + [800 * f, 450 * f, f]
    A = V[:, :2] * (w, h)
    if (o[2] - 0.5 * abs(A[2]).sum()) < 10:
        return
    raw = q @ A.T + o
    front = raw[:, :2] / raw[:, 2:]
    if dep:
        far = raw + V[:, 2] * dep
        back = far[:, :2] / far[:, 2:]
        dx, dy = (front[j] - front[i]).T
        u, v = (back[i] - front[i]).T
        visible = dx * v > dy * u + 0.0001
        ids = np.where(visible)[0]
        if len(ids):
            l = i[ids]
            r = j[ids]
            pts = np.stack([front[l], front[r], back[r], back[l]], axis=1)
            quad = s.Path.Make(
                list(map(tuple, pts.reshape(-1, 2).tolist())),
                [0, 1, 1, 1, 5] * len(ids),
                [],
                s.PathFillType.kWinding,
                True,
            )
            c.drawPath(quad, pen(shade))
    out = s.Path()
    p.transform(s.Matrix.MakeAll(*(np.column_stack((A, o)) / o[2]).ravel()), out)
    c.drawPath(out, pen(col))
    if stroke:
        c.drawPath(out, pen(edge, stroke))


def portrait(c, t, x, y, z, angle=0, mood=-0.6, gaze=0, eye=1):
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    c.scale(z, z)
    from girl import girl

    girl(c, t, K, W, R, eye, mood, gaze)
    c.restore()


def maze(c, t):
    c.save()
    u = t % 5 / 5
    # Compress the camera tracking into each 3+3+2 arpeggio
    n = 16 * u
    beat = 0 if n % 8 < 3 else 3 if n % 8 < 6 else 6
    lead = (n % 8 - beat) / (2 if beat == 6 else 3)
    pulse = 1 - (1 - lead) ** 3
    track = u + 0.042 * (pulse - lead)
    if t < 80:
        c.clear(R)
        a = smooth(u)
        V = view(-0.89 * a, -0.49 * a, 0.62 * a)
        z = 490 * a - 645 * smooth((u - 0.55) / 0.52)
        ox = 1000 * a
        for j in (-1, 0, 1):
            for i in (-1, 0, 1, 2):
                x = i * (935 + 450 * (1 - smooth(u * 3))) - ox
                y = j * 960 - 220 * a
                if abs(x) > 2300 or abs(y) > 1300:
                    continue

                d = a * (220 + 120 * ((i + 2 * j) % 3))
                draw(
                    c,
                    "記憶迷宮無言葉私君"[((j + 1) * 3 + i + 2) % 9] if i or j else "言",
                    V,
                    x,
                    y,
                    z - d,
                    860,
                    860,
                    d,
                    K if (i + j) % 2 == 0 else W,
                    W if (i + j) % 2 == 0 else K,
                    1.6,
                    R,
                )
    elif t < 85:
        c.clear(K)
        roll = 0.48 * cos(5 * u) - 1.65 * u
        V = view(0, 0, roll)
        c.rotate(roll * 180 / pi, 800, 450)
        for j in range(-8, 9):
            for k in (-1, 1):
                c.drawLine(
                    800 + j * 37,
                    450 + k * 300,
                    800 + j * 360,
                    450 + k * 3000,
                    pen(W, 1.6),
                )
        c.rotate(-roll * 180 / pi, 800, 450)
        portrait(c, t, 800, 450, 0.27 + 2.6 * u**4, -20 + 9 * u, gaze=sin(6 * u))
        for j in range(9, -1, -1):
            z = (j - 8 * track) * 560 - 1190
            if z < -1410:
                continue
            draw(
                c,
                "口",
                V,
                55 * sin(j),
                -32,
                z,
                1240,
                1240,
                300,
                (W, R, W)[j % 3],
                (R, K, K)[j % 3],
                1.5,
                W if j % 3 else K,
            )
    elif t < 90:
        c.clear(W)
        c.rotate(-13 + 22 * u, 800, 450)
        # red moon behind the landing
        c.drawCircle(800, 260, 183 + 145 * u, pen(R))
        V = view(0, 0)
        for k in (-1, 1):
            for j in range(8, -1, -1):
                z = (j - 6 * track) * 570 - 950
                if z < -1050:
                    continue
                draw(
                    c,
                    "言語無限迷宮字夢情愛"[j],
                    V,
                    k * (1160 + 510 * smooth((-z - 550) / 500)),
                    -80,
                    z,
                    1180,
                    1840,
                    300,
                    K,
                    R,
                    0,
                    W,
                )
        portrait(c, t, 800, 324 - 96 * u, 0.26 + 0.51 * u, -5 + 8 * u, gaze=-0.6 + u)
        for j in range(19):
            z = 1400 - 142 * j - 1430 * track
            if z < -1410:
                continue
            y = 26 + 21 * j
            draw(c, "一", V, 0, y, z, 1190, 85, 143, K, R, 1, W)
    elif t < 95:
        c.clear(K)
        z = 0.97 + 1.7 * u
        V = view(0, 0, 0.19 - 0.48 * u)
        rings = []
        for k in [-1, 0]:
            for j, ch in enumerate("言葉にならない君への気持ち"):
                a = j * pi * 2 / 13 + 4 * track * (1 - 0.45 * abs(k)) + k * 2
                rings.append((cos(a) * 910, 910 * sin(a), k * 470, ch))
        portraitdrawn = False
        for d, x, y, ch in sorted(rings, reverse=True):
            if d < 0 and not portraitdrawn:
                portrait(
                    c,
                    t,
                    800,
                    368,
                    z,
                    9 - 18 * u,
                    -1,
                    sin(u * 5),
                    1 - smooth((u - 0.78) / 0.22),
                )
                portraitdrawn = True
            if abs(x) * 1450 / (d + 1930 - 170 * u) > 1400:
                continue
            draw(
                c,
                ch,
                V,
                x,
                y + 230,
                d + 480 - 170 * u,
                343,
                343,
                55 if d < 0 else 0,
                R if d < 0 else W,
                K,
                1.3 if d < 0 else 0,
                W if d < 0 else R,
            )
    else:
        a = 1 - smooth(u / 0.875)
        f = smooth((u - 0.16) / 0.47)
        bg = s.ColorSetRGB(int(243 - 57 * f), int(38 + 217 * f), int(35 * (1 - f)))
        c.clear(bg)
        V = view(0.48 * a, 0.77 * a, -1.18 * a)
        draw(c, "愛", V, 70 * a, -40 * a, -510 * a, 860, 860, 500 * a, K, W, 2 * a, bg)
    c.restore()


if __name__ == "__main__":
    import time

    srf = s.Surface(1280, 1080)
    c = srf.getCanvas()
    for n in range(24):
        c.save()
        c.translate(320 * (n % 4), 180 * (n // 4))
        c.scale(0.2, 0.2)
        c.clipRect(s.Rect.MakeWH(1600, 900))
        start = time.time()
        maze(c, 75 + n + 0.43)
        print(round((time.time() - start) * 1000), end=" ")
        c.restore()
    srf.makeImageSnapshot().save("/tmp/maze.jpg", s.kJPEG, 90)
