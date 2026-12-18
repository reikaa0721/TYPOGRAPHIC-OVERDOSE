"""Letter Without Ink.  192 BPM, all instruments synthesized."""

import numpy as np
from scipy import signal
from scipy.io.wavfile import write
from functools import lru_cache
from numpy import exp, sin, pi, tanh, clip

S = 48000
B = 60 / 192
T = 150
N = S * T
rng = np.random.default_rng(2204)
rand = rng.uniform
tau = pi * 2


def noise(t):
    return rng.standard_normal(len(t), dtype="f")


def time(s):
    return np.arange(round(s * S), dtype="f") / S


def filt(x, hz, mode="lowpass", n=2):
    return signal.sosfilt(signal.butter(n, hz, mode, fs=S, output="sos").astype("f"), x)


def band(x, a, b):
    return filt(filt(x, a, "highpass"), b)


def scale(x):
    return x / (np.max(np.abs(x)) + 0.00001)


def env(t, a, d, r):
    return clip(t / a, 0, 1) * exp(-np.maximum(t - d, 0) / r)


def bus():
    return np.zeros((2, N), dtype="f")


drums, keys, vocal, bass, guit = map(lambda _: bus(), range(5))
duck = np.ones(N, dtype="f")


def put(b, s, x, v, p=0):
    i = round(s * S)
    if i >= N:
        return
    if i < 0:
        x = x[-i:]
        i = 0
    x = x[: N - i] * v
    b[0, i : i + len(x)] += x * (1 - p) ** 0.5
    b[1, i : i + len(x)] += x * (1 + p) ** 0.5


def freq(n):
    return 440 * 2 ** ((n - 69) / 12)


@lru_cache(900)
def synth(kind, n, length, side=0):
    f = freq(n)
    d = length * B
    release = dict(
        piano=0.34,
        glass=0.57,
        pad=0.21,
        chip=0.058,
        pluck=0.045,
        rock=0.018,
        sub=0.015,
        rev=0.07,
    )[kind]
    t = time(d + 4.8 * release)
    a = t * f * tau
    if kind == "piano" or kind == "glass":
        glass = kind == "glass"
        x = 0
        for i, k in enumerate(
            [1, 2, 3, 4, 5, 6, 7, 8] if not glass else [1, 2.004, 3.02, 4.75, 6.3, 8.74]
        ):
            q = k * (1 + 0.00019 * k * k)
            if f * q > 15400:
                break
            x += (
                (
                    [1, 0.55, 0.19, 0.18, 0.085, 0.071, 0.03, 0.045]
                    if not glass
                    else [1, 0.25, 0.08, 0.22, 0.13, 0.067]
                )[i]
                * (0.67 * sin(q * a) + 0.33 * sin(q * a * 1.0027))
                * exp(-t * (0.55 + 0.68 * k) * (f / 420) ** 0.4)
            )
        x += 0.047 * band(noise(t), 800, 5000) * exp(-t * 80)
        return x * env(t, 0.003, d, release)
    if kind == "sub":
        a = a + 0.26 * (1 - exp(-60 * t))
        x = tanh(
            1.32 * sin(a)
            + 0.48 * sin(2 * a)
            + 0.26 * sin(3 * a)
            + 0.17 * sin(4 * a)
            + 0.09 * sin(6 * a)
            + 0.05 * sin(8 * a)
        )
        return (
            (x + 0.09 * band(noise(t), 350, 3600) * exp(-t * 56))
            * env(t, 0.002, d, release)
            * (0.8 + 0.2 * exp(-t * 6))
        )
    if kind == "rock":
        # Pair of strings through separate saturated cabinet models.
        x = 0
        for k in [1, 1.498, 2]:
            phase = (
                a * (1 + side * 0.002 + rand(-0.001, 0.001)) * k
                + rand(0, 5)
                + 0.9 * (1 - exp(-38 * t))
            )
            x += (
                sin(phase)
                + 0.47 * sin(phase * 2)
                + 0.12 * sin(phase * 3)
                + 0.22 * sin(phase * 4)
                + 0.1 * sin(phase * 6)
            ) * exp(-t * 2)
        x += band(noise(t), 1200, 4100) * exp(-t * 110)
        x = tanh(2.3 * x)
        x = band(x, 128, 3750 + side * 380) + 0.34 * band(x, 820, 1650)
        return x * env(t, 0.002, d, release)
    if kind in ("chip", "pluck"):
        x = sin(a + (0.65 + 1.6 * exp(-19 * t)) * sin(a * 2.001)) + 0.21 * sin(a * 2)
        if kind == "chip":
            x += 0.26 * tanh(5 * sin(a * 1.006))
        return x * env(t, 0.002, d, release) * exp(-t * (6 if kind == "pluck" else 2))
    if kind == "pad":
        x = 0
        for q in [-0.006, 0.004, 0.0002]:
            ph = a * (1 + q + side * 0.002) + 0.25 * sin(t * 11 + side) + rand(0, 5)
            x += sum(sin(ph * k) / k for k in [1, 2, 3, 4, 5, 6])
        return x * 0.37 * env(t, 0.19, d, release)
    if kind == "rev":
        return synth("piano", n, length)[::-1][-len(t) :] * env(t, 0.06, d, 0.1)


def note(b, s, k, n, l, v, p=0, side=0):
    put(b, s, synth(k, n, l, side), v, p)


# Glottal oscillator exciting moving vowel formants.
def sing(s, n, l, v, prev, syll, p=0):
    d = l * B - 0.015
    t = time(d + 0.115)
    vib = sin(t * 34) * clip((t - 0.073) * 6, 0, 1) * 0.22
    pitch = (
        n
        + vib
        + np.clip(prev - n, -3, 3) * exp(-t * 82)
        - 0.47 * exp(-t * 53)
        - 0.30 * clip((t - d + 0.068) * 15, 0, 1)
    )
    a = (tau / S * np.cumsum(440 * 2 ** ((pitch - 69) / 12), dtype="d")).astype("f")
    form = [
        (820, 1340, 2900),
        (490, 1940, 2630),
        (340, 2150, 3010),
        (560, 990, 2510),
        (390, 1210, 2420),
    ]

    def coef(idx):
        F, G, H = form[idx % 5]
        h = np.arange(1, 15)
        f = freq(n) * h
        r = (
            0.32
            + 0.86 * exp(-(((f - F) / 315) ** 2))
            + 0.95 * exp(-(((f - G) / 290) ** 2))
            + 0.62 * exp(-(((f - H) / 370) ** 2))
        ) / h**0.78
        r[0] += 0.19
        return r / np.linalg.norm(r)

    c = coef(syll)
    z = coef(syll + 2)
    u = 0.67 * exp(-t * 27)
    x = sum((c[i] + (z[i] - c[i]) * u) * sin(a * (i + 1) + 0.35 * i) for i in range(14))
    x += band(noise(t), 3200, 9000) * (0.093 + 0.62 * exp(-t * 47))
    x += 0.21 * sin(a * 1.004) + 0.17 * sin(a * 0.995 + 0.6)
    put(
        vocal,
        s,
        tanh(x * 0.94) * env(t, 0.013, d, 0.017) * (0.79 + 0.21 * exp(-t * 9)),
        v,
        p,
    )


# Percussion
t = time(1)
kick = tanh(
    1.55
    * sin(tau * (48 * t + 2.2 * (1 - exp(-55 * t)) + 0.25 * (1 - exp(-490 * t))))
    * exp(-t * 10)
    + 0.47 * noise(t) * exp(-t * 335)
)
sn = scale(
    tanh(
        1.4 * sin(tau * (182 * t + 0.85 * (1 - exp(-68 * t)))) * exp(-t * 23)
        + 0.48 * sin(tau * 338 * t) * exp(-t * 16)
        + band(noise(t), 1100, 11000)
        * (exp(-t * 13) + 0.44 * exp(-(((t - 0.023) / 0.009) ** 2)))
    )
)
clap = band(noise(t), 660, 7200) * (
    exp(-t * 15) + sum(exp(-(((t - u) / 0.0024) ** 2)) for u in [0.007, 0.014, 0.022])
)
hat = filt(
    noise(t)
    + 0.32 * sum(np.sign(sin(tau * f * t)) for f in [4310, 5229, 7020, 8398, 10251]),
    7200,
    "highpass",
)
rim = band(noise(t), 1700, 5100) * exp(-t * 77) + 0.55 * sin(t * 11400) * exp(-t * 94)


def hit(s, k, v=1, p=0):
    if k == "K":
        put(drums, s, kick, 0.84 * v)
        i = round(s * S)
        a = 1 - 0.59 * v * exp(-t * 13)
        duck[i : i + S] = np.minimum(duck[i : i + S], a[: N - i])
    if k == "S":
        put(drums, s, sn, 0.74 * v)
        for j in (-1, 1):
            put(drums, s + 0.018 + j * 0.006, clap, 0.21 * v, j * 0.58)
    if k == "R":
        put(drums, s, rim, 0.49 * v, p)
    if k in "HO":
        put(drums, s, hat * exp(-t * (56 if k == "H" else 13)), 0.155 * v, p)
    if k == "T":
        f = 133 - p * 63
        put(
            drums,
            s,
            (
                sin(tau * (f * t + 0.85 * (1 - exp(-30 * t))))
                + 0.45 * band(noise(t), 350, 4900) * exp(-t * 48)
            )
            * exp(-t * 11),
            v * 0.65,
            p,
        )


def swell(s, d, v, reverse=False):
    t = time(d)
    for j in [-1, 1]:
        x = band(noise(t), 1600 if reverse else 5100, 14500) * exp(-5 * t / d)
        x += 0.23 * band(noise(t), 620, 4210) * exp(-8 * t / d)
        put(
            drums,
            s - d if reverse else s,
            x[::-1] if reverse else x,
            0.16 * v,
            j * 0.87,
        )


# Four bars per row, each symbol is an eighth note at 192.
# The second letter of the alphabetic extension (b) is B5.
chords = {
    "D": (38, [57, 61, 64, 66]),
    "E": (40, [56, 59, 62, 66]),
    "e": (40, [56, 59, 64, 68]),
    "F": (30, [57, 61, 64, 68]),
    "C": (37, [56, 59, 64, 68]),
    "X": (37, [53, 59, 61, 68]),
    "B": (35, [54, 57, 61, 62]),
    "A": (33, [56, 61, 64, 71]),
    "G": (32, [56, 59, 62, 66]),
    "H": (37, [57, 61, 64, 69]),
    "S": (37, [54, 59, 61, 68]),
    "L": (33, [55, 61, 64, 69]),
    "Y": (41, [56, 59, 61, 65]),
    "Z": (38, [57, 61, 64, 68]),
    "M": (38, [57, 60, 65, 68]),
}
score = [
    ("DDee", "____5--4 3---2-1- 2--4---- ________"),
    ("CCFF", "__2-3--5 4-3----- 1------- ____0-1-"),
    ("DDee", "3---5--4 3-2----- 4--5--7- 5---4---"),
    ("BBSX", "3-4-1--- 2---0--- 1------- _____025"),
    ("DeCF", "3--5_4-3 2-4-7--- __5_4-32 1---_01-"),
    ("DeAF", "3-35-6-5 4-24--2- 3--2--0- 1---____"),
    ("DeCF", "_35-54-3 2-4-5-7- 9--7--5- 8---_53-"),
    ("BGXS", "4-4-_35- 4-32--4- 5------- ____02-1"),
    ("BHSX", "1--3--4- 5--7--5- 4-55-7-9 5---____"),
    ("DeCF", "a--9-8-5 7-9--7-4 5--7--9- 8---5-78"),
    ("DeAL", "a--9-8-5 7-9--7-4 5-3-5-7- a---_ab-"),
    ("DeCF", "c--b-a-8 9--7--4- 5-7-9--7 8---_53-"),
    ("BHGS", "4--5--6- 5--3--1- 2-3-4--2 5---____"),
    ("DeCF", "a--9-8-5 7-9--7-4 5--7--9- 8---a-98"),
    ("BXSF", "b--a--8- 9-5---4- 1------- ________"),
    ("FFZZ", "____1--- ____5--- ___7---- ____2---"),
    ("BBXX", "4-----3- __2---1- 5------- ________"),
    ("FFDD", "__1---4- __3---2- 1---7--- ___5----"),
    ("BGXY", "4--3--2- 1--0--2- 5------- _____45-"),
    ("DHSX", "6--5--3- 5--7--5- 4-55-7-9 5---____"),
    ("DeCF", "a--9-8-5 7-9--7-4 5--7--9- 8-5-87-8"),
    ("DeAL", "a--9-8-5 7-9--7-4 5-7-5-7- a---ba9b"),
    ("DeCF", "c--b-a-8 9--7--4- 5-7-9--7 8---_53-"),
    ("BHSX", "4--5--6- 5--3--1- 2-3-4--2 5---_579"),
    ("DeCF", "a--9-8-5 7-9--7-4 5--7--9- 8---a-9-"),
    ("DeAL", "a--9-8-5 7-9--7-4 5--7--a- c---b-a-"),
    ("DeSF", "8--9--a- 9-7--5-- 4-5-7--9 8-------"),
    ("DDee", "a--9-8-5 7-9--7-4 5------- ____4---"),
    ("BBFF", "3---2--- 1---0--- __1----- --------"),
    ("FFFF", "________ ________ ________ ________"),
]


def pitch(i):
    return 66 + 12 * ((i - 1) // 7) + [0, 2, 3, 5, 7, 8, 10][(i - 1) % 7]


prev = 66
for j, (seq, line) in enumerate(score):
    print("Scoring", j * 5, flush=True)
    start = j * 5
    h = 2 if j >= 24 else 0
    chorus = j in [9, 10, 11, 12, 13, 14, 20, 21, 22, 24, 25, 26]
    verse = 4 <= j < 9
    maze = 15 <= j < 20
    build = j in [8, 19]
    stop = {8: 14, 14: 12, 19: 14, 23: 14, 26: 13}.get(j, 16)
    line = line.replace(" ", "")
    assert len(line) == 32
    for i, ch in enumerate(line):
        if ch in "_-":
            continue
        q = int(ch, 16)
        n = pitch(q) + h
        m = i + 1
        while m < 32 and line[m] == "-":
            m += 1
        l = (m - i) / 2
        s = start + i * B / 2
        if chorus or verse or j in [19, 23]:
            sing(
                s,
                n,
                l,
                0.48 if chorus else 0.38 if j != 23 else 0.33,
                prev,
                (q + j) % 5,
            )
            if j in [10, 12, 14, 21, 22, 24, 25, 26] and l >= 1:
                sing(
                    s + 0.016,
                    pitch(q - 2) + h,
                    l * 0.93,
                    0.143,
                    prev - 3,
                    (q + j + 1) % 5,
                    0.43,
                )
                sing(s + 0.029, n - 12, l, 0.175, prev - 12, 3, -0.45)
            if chorus:
                note(keys, s, "chip", n, l, 0.077, -0.12)
                if j >= 20:
                    # Octave doubles in the second refrain.
                    note(guit, s + 0.012, "rock", n - 24, l * 0.91, 0.16, -0.72, 1)
                    note(guit, s + 0.021, "rock", n - 24, l * 0.91, 0.16, 0.72, -1)
                    if j in [20, 22, 26] and i % 4 == 0:
                        sing(s + 0.022, n - 12, l * 0.71, 0.14, prev - 12, 2, 0.49)
            if verse and i % 2 == 0:
                note(keys, s + 0.005, "glass", n + 12, 0.39, 0.091, 0.48)
        else:
            if j >= 27:
                n -= 12
            note(
                vocal,
                s,
                "glass" if j != 28 else "piano",
                n,
                l,
                0.29 if j < 15 else 0.21,
                -0.14,
            )
            if j in [0, 1, 2, 3, 27]:
                note(keys, s + 0.012, "piano", n - 12, l, 0.19, 0.12)
            if maze:
                note(keys, s + 0.02, "rev", n - 12, 1.43, 0.145, 0.51)
        prev = n
    if j >= 29:
        continue
    for a, c in enumerate(seq):
        if a * 4 >= stop or (j == 28 and a == 3):
            continue
        root, vo = chords[c]
        root += h
        vo = [x + h for x in vo]
        if j == 28 and a == 2:
            vo = [57 + h, 61 + h, 66 + h, 68 + h, 73 + h]
            root = 30 + h
        s = start + a * 4 * B
        if j == 28 and a == 2:
            s = 144
        L = min(4, stop - a * 4)
        # felt piano, rolling broken voicings
        if j < 4 or j >= 27 or maze or j == 23:
            if a % 2 == 0 or j in [3, 18, 19, 23]:
                l = 5 if j < 4 else 7 if j >= 27 else L
                note(keys, s, "piano", root + 12, l, 0.247, -0.14)
                if j == 28 and a == 2:
                    note(keys, s, "piano", root, 9, 0.27)
                for k, p in enumerate(vo):
                    note(
                        keys,
                        s + 0.019 * (k + 1),
                        "piano",
                        p,
                        l,
                        0.125 if maze else 0.138,
                        0.28 - k * 0.17,
                    )
            if j in [2, 3, 27, 28] and (j != 28 or a < 2):
                for k in range(3):
                    note(
                        keys,
                        s + B * (k + 1),
                        "piano",
                        vo[[1, 3, 2][k]] + (12 if k == 1 else 0),
                        1.3,
                        0.076,
                        0.24,
                    )
            if maze:
                for k in [0, 3, 6]:
                    note(
                        keys,
                        s + B * k / 2,
                        "pluck",
                        vo[(k // 3 + a) % 4] + 12,
                        0.48,
                        0.153,
                        0.65 - k * 0.21,
                    )
                note(bass, s, "sub", root, L - 0.12, 0.29)
            if j in [2, 3, 15, 16, 17, 18, 19, 23, 27, 28]:
                for p in vo:
                    for side in [-1, 1]:
                        note(keys, s, "pad", p, L, 0.056, side * 0.74, side)
        if chorus or verse or build:
            patt = (
                [(0, 1.28), (1.5, 0.35), (2, 0.68), (3, 0.4), (3.5, 0.43)]
                if chorus
                else [(0, 0.56), (0.75, 0.55), (1.5, 0.87), (3, 0.79)]
            )
            if a == 3:
                patt = [
                    (0, 0.95),
                    (1.5, 0.4),
                    (2, 0.47),
                    (2.5, 0.41),
                    (3, 0.43),
                    (3.5, 0.44),
                ]
            for k, (at, l) in enumerate(patt):
                if at >= L:
                    continue
                p = root + (12 if k in [1, 4] else 7 if k == 3 else 0)
                note(bass, s + B * at, "sub", p, l, 0.50 if chorus else 0.434)
            if chorus or build:
                for side in [-1, 1]:
                    for at, l in (
                        [(0, 1.37), (1.5, 0.37), (2, 1), (3, 0.38), (3.5, 0.39)]
                        if a % 2 == 0
                        else [(0, 1.89), (2, 0.33), (2.5, 1.31)]
                    ):
                        if at < L:
                            note(
                                guit,
                                s + B * at + 0.007 * side,
                                "rock",
                                root + 12,
                                l,
                                0.206 if chorus else 0.128,
                                side * 0.83,
                                side,
                            )
                    for p in vo:
                        note(keys, s, "pad", p, L, 0.066, side * 0.73, side)
                for k in range(2 * L):
                    p = vo[[0, 2, 1, 3, 2, 1, 2, 3][k]] + (12 if k % 4 != 0 else 0)
                    note(
                        keys,
                        s + B * k / 2,
                        "pluck",
                        p,
                        0.49,
                        0.123 if j >= 20 else 0.089,
                        0.75 * sin(j + k * 1.4),
                    )
            if verse:
                for at, l in [(0, 0.63), (1.5, 0.37), (2.5, 0.83)]:
                    if at >= L:
                        continue
                    for k, p in enumerate(vo):
                        note(
                            keys,
                            s + at * B + 0.006 * k,
                            "pluck",
                            p,
                            l,
                            0.163,
                            0.5 - 0.29 * k,
                        )
                        note(
                            keys,
                            s + at * B + 0.004 * k,
                            "piano",
                            p,
                            l,
                            0.113,
                            -0.42 + 0.19 * k,
                        )
                for at in [1, 2, 3.5]:
                    if at < L:
                        note(
                            keys,
                            s + at * B,
                            "chip",
                            vo[int(at)] + 12,
                            0.27,
                            0.11,
                            rand(-0.73, 0.73),
                        )
    # Rhythm section
    if j in [2, 3, 15, 16, 17, 18]:
        for k in [0, 4, 8, 12]:
            hit(start + B * k, "K", 0.37)
            hit(start + B * (k + 0.57), "K", 0.19)
            if maze:
                hit(start + B * (k + 3), "R", 0.39, rand(-0.67, 0.67))
    if chorus or verse or build:
        kicks = (
            [0, 1.5, 2.5, 4, 5, 7, 8, 9.5, 11, 12, 13.5]
            if verse
            else [0, 1.5, 2, 3.5, 4, 6, 6.5, 8, 9.5, 10, 12, 13.5, 14]
        )
        if j in [11, 13, 20, 21, 24, 25]:
            kicks = [0, 1, 2, 3, 4, 5.5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
        if j == 22:
            kicks = [0, 1.5, 4.5, 5, 7.5, 8, 9.5, 10.5, 12]
        if build:
            kicks = [0, 4, 8, 10, 12, 13]
        for k in kicks:
            if k < stop:
                hit(start + k * B, "K", 1 if chorus else 0.87)
        for k in (
            [2, 6, 10, 14] if verse or j in (14, 22) else [1, 3, 5, 7, 9, 11, 13, 15]
        ):
            if k < stop:
                hit(start + k * B + 0.006, "S", 1 if chorus else 0.83)
        if j in [20, 21, 24, 25, 26]:
            for k in [0, 4, 8, 12]:
                if k + 3 >= stop:
                    continue
                swell(start + B * k, 0.49, 0.57)
                for offset in [1.75, 2.5, 3.25, 3.5, 3.75]:
                    hit(
                        start + B * (k + offset),
                        "H",
                        0.46 + 0.17 * sin(k + offset),
                        0.56 * sin(offset * 8),
                    )
            for k in [2.5, 4.5, 7.25, 8.75, 10.5, 11.25, 12.5, 14.5]:
                if k < stop:
                    hit(start + B * k, "K", 0.56)
        if j in [5, 7, 9, 10, 11, 12, 13, 20, 21, 22, 24, 25]:
            for k in [3.75, 6.5, 11.75, 14.5]:
                hit(start + B * k, "S", 0.25)
        for k in range(stop * 2):
            hit(
                start + B * (k / 2) + rand(0, 0.008),
                "O" if (k % 4 == 3 or (chorus and k % 2)) else "H",
                rand(0.53, 0.84) if k % 2 else rand(0.27, 0.49),
                0.27 if k % 2 else -0.3,
            )
        if build:
            for k in range(12, 28):
                hit(start + B * k / 2, "S", 0.16 + 0.67 * ((k - 12) / 16))
        if j in [5, 7, 10, 12, 21, 22, 25, 26]:
            for k in range(8):
                hit(
                    start + B * (stop - 2 + k * 0.25),
                    "T" if k // 2 != 1 else "S",
                    0.44 if k % 2 else 0.72,
                    (k - 3) / 5,
                )
    if j in [4, 9, 11, 13, 15, 20, 22, 24, 25, 27]:
        swell(start, 2.44, 1 if chorus else 0.62)
    if j in [4, 6, 9, 11, 13, 15, 17, 20, 23, 24, 26, 27]:
        end = start - (0.625 if j in [9, 20, 24, 27] else 0)
        swell(end, 2.37, 1, True)
        for p in [66, 73, 78]:
            note(keys, end - 1.25, "rev", p + h, 3.7, 0.14)
# Print impacts and a receding typewriter
for s in [
    4.375,
    7.5,
    13.75,
    18.75,
    26.25,
    33.75,
    38.75,
    44.375,
    45,
    55,
    65,
    75,
    80,
    85,
    90,
    95,
    99.375,
    100,
    110,
    115,
    119.375,
    120,
    130,
    134,
    144,
]:
    for i in range(3):
        hit(s + i * 0.046, "R", 0.29 / (1 + i), 0.35 - i * 0.4)
        put(
            keys,
            s + i * 0.046,
            sin(tau * t * (690 + 320 * i)) * exp(-t * 63),
            0.14 / (i + 1),
            -0.54 + i * 0.41,
        )
    if s in [45, 75, 100, 115, 120, 134]:
        t2 = time(2)
        put(
            drums,
            s,
            sin(tau * (32 * t2 + 2 * (1 - exp(-10 * t2)))) * exp(-t2 * 2.8),
            0.42,
        )


# Mix
def rms(x):
    return np.sqrt(np.mean(x * x))


def delay(y, d):
    return np.pad(y[: N - round(d * S)], (round(d * S), 0))


for a, name in zip(
    [drums, keys, vocal, bass, guit], ["drums", "keys", "vocal", "bass", "guit"]
):
    print(
        name,
        " ".join(
            str(round(rms(a[:, j * S : (j + 5) * S]), 3))
            for j in [0, 20, 45, 75, 100, 115, 120, 135]
        ),
    )
guit *= duck**0.61
bass *= duck**1.42
keys *= duck**0.83
vocal *= duck**0.21
# As the type fractures, phrases acquire gates of their own.
for s in [
    101.25,
    103.75,
    106.25,
    108.75,
    110,
    111.25,
    112.5,
    113.75,
    122.5,
    126.25,
    128.75,
]:
    n = round(B * S * 4)
    t3 = np.arange(n) / S
    start = round(s * S)
    frac = (t3 / B * (4 if s in (108.75, 113.75) else 2)) % 1
    g = 0.17 + 0.83 * clip(np.minimum(frac, 0.78 - frac) * 12, 0, 1)
    for layer in (guit, bass, keys):
        layer[:, start : start + n] *= g
    if 110 <= s < 115:
        vocal[:, start : start + n] *= 0.3 + 0.7 * g
        put(
            bass, s, sin(tau * (34 * t3 + 6 * (1 - exp(-10 * t3)))) * exp(-t3 * 4), 0.39
        )
# Graphite scratches and one intake of breath before each cut.
for s in [19.375, 44.375, 74.375, 99.375, 119.375, 134.375]:
    t3 = time(0.54)
    y = band(noise(t3), 820, 2380) + 0.35 * band(noise(t3), 4000, 9000)
    y *= sin(pi * t3 / 0.54) ** 2
    put(keys, s + 0.028, y, 0.145, -0.29)
    put(keys, s + 0.061, y, 0.09, 0.43)
dry = drums + keys + vocal + bass + guit
for ch in range(2):
    for k in range(1, 5):
        y = vocal[1 - ch] + 0.45 * keys[1 - ch]
        dry[ch] += (
            delay(band(y, 480, 5500), B * 1.5 * k)
            * (0.27 if (k + ch) % 2 else 0.074)
            * 0.62 ** (k - 1)
        )
    rt = time(2.6)
    ir = noise(rt) * exp(-rt * 2.91) * clip((rt - 0.027) / 0.05, 0, 1)
    ir /= np.linalg.norm(ir)
    y = keys[ch] * 0.32 + vocal[ch] * 0.33 + guit[ch] * 0.17 + drums[ch] * 0.13
    dry[ch] += signal.oaconvolve(band(y, 240, 8200), ir)[:N]
    dry[ch] = band(dry[ch], 28, 17700)
# 8ms lookahead master
size = 480
loud = np.sqrt(np.mean(dry.reshape(2, -1, size) ** 2, axis=(0, 2)))
g = 1
for i, r in enumerate(loud):
    target = (0.162 / max(0.162, r)) ** 0.54
    g += (target - g) * (0.67 if target < g else 0.061)
    loud[i] = g
dry *= np.interp(np.arange(N), np.arange(len(loud)) * size - size, loud).astype("f")
dry[:, -S * 3 :] *= np.linspace(1, 0, S * 3)
# Spin down the printed mix before returning to silence.
for s, d in [(74.375, 0.625), (133.75, 1.25)]:
    idx = round(s * S)
    n = round(d * S)
    x = np.arange(n)
    for ch in range(2):
        dry[ch, idx : idx + n] = np.interp(
            x - 0.5 * x * x / n, x, dry[ch, idx : idx + n]
        ) * clip((1 - x / n) * 1.88, 0, 1)
# Fine tracing noise, as a paper ground for the exposed notes.
for ch in range(2):
    air = band(rng.normal(size=N).astype("f"), 300, 5700)
    crack = band((rng.random(N) < 0.00055) * rng.normal(size=N).astype("f"), 220, 8800)
    dry[ch] += (0.006 * air + 0.079 * crack) * np.linspace(1, 0.65, N, dtype="f")
gain = np.interp(
    np.arange(N),
    S
    * np.array(
        [
            0,
            5,
            14,
            18,
            20,
            40,
            45,
            67,
            75,
            80,
            94,
            100,
            114,
            115,
            118,
            120,
            133,
            135,
            140,
            146,
            150,
        ]
    ),
    [
        0.36,
        0.50,
        0.56,
        0.62,
        0.87,
        0.86,
        1,
        1,
        0.65,
        0.56,
        0.60,
        1,
        1,
        0.65,
        0.67,
        1.04,
        1.04,
        0.56,
        0.48,
        0.42,
        0,
    ],
)
dry = tanh(dry * 1.32 * gain) * 0.89
print("rms", rms(dry))
write("music.wav", S, (dry.T * 32767).astype("int16"))
