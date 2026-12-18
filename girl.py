"""Ink plates for Rei."""

import skia as s
from functools import lru_cache
from math import sin, cos
import re


@lru_cache(2048)
def curve(d):
    p = s.Path()
    f = dict(M=p.moveTo, L=p.lineTo, Q=p.quadTo, C=p.cubicTo, Z=p.close)
    for k, pts in re.findall(r"([MLQCZ])([^MLQCZ]*)", d):
        f[k](*map(float, pts.split()))
    return p


@lru_cache(256)
def paint(color, w=0):
    p = s.Paint(Color=color, AntiAlias=True)
    if w:
        p.setStyle(s.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeMiter(3)
    return p


def mix(a, b, v):
    return 0xFF000000 + sum(
        round(((a >> i) & 255) * (1 - v) + ((b >> i) & 255) * v) << i
        for i in (0, 8, 16)
    )


def girl(c, t, ink, paper, accent, eye=1, mood=0, gaze=0, mouth=0):
    k, w, r = map(int, (ink, paper, accent))
    h = mix(w, k, 0.21)
    g = mix(w, r, 0.31)
    b = mix(k, r, 0.41)
    e = eye
    m = mood

    def path(d, col=None, sw=0, sc=k):
        p = curve(d) if type(d) == str else d
        if col is not None:
            c.drawPath(p, paint(col))
        if sw:
            c.drawPath(p, paint(sc, sw))

    def line(d, sw=1, col=k):
        path(d, None, sw, col)

    def oval(x, y, a, l, col):
        c.drawOval(s.Rect.MakeLTRB(x - a, y - l, x + a, y + l), paint(col))

    def star(x, y, a, col):
        c.save()
        c.translate(x, y)
        c.scale(a, a)
        path("M0 -1.4 Q.08 -.1 1 0 Q.1 .08 0 1.4 Q-.08 .1 -1 0 Q-.1 -.08 0 -1.4", col)
        c.restore()

    # Chiffon blouse
    breath = sin(3.14 * t * 0.61)
    c.save()
    c.translate(0, -3 * breath)
    path(
        "M-63 74 L-67 169 L-212 220 L-159 497 L-174 622 L175 635 L159 512 L213 220 L67 169 L61 74Z",
        w,
        4,
    )
    path("M-61 87 L65 69 L66 158 L-16 222 L-53 176 L-37 173 L-64 154Z", k)
    path("M-42 174 L23 151 L-14 190Z", h)
    path("M-186 616 Q0 639 177 612 L193 724 L-203 724Z", k, 4)
    for j in [-1, 1]:
        c.save()
        c.scale(j, 1)
        path(
            "M180 207 Q245 211 253 244 Q260 279 268 290 L263 291 Q281 321 286 392 L306 423 L297 436 L311 510 L315 564 L322 568 L323 695 L194 695 L174 465 L153 369Z",
            w,
            4,
        )
        path(
            "M157 333 L214 266 L192 317 L225 282 Q194 333 207 372 L257 444 L207 406 L222 481 L209 463 L207 542 L245 613 L197 579 L187 491 L166 422Z",
            k,
        )
        path(
            "M203 332 Q250 377 261 422 L240 396 L283 454 L224 398 L246 409Z M258 289 L268 352 L253 326 L265 365 L228 287Z M287 438 L280 500 L291 477 L312 570 L295 549 L304 594 L262 484Z",
            h,
        )
        line(
            "M236 252 Q261 305 237 315 M280 393 L294 425 L270 470 M204 392 L233 414 M209 554 L244 587",
            1.4,
        )
        path(
            "M160 341 Q197 386 177 498 L168 549 L192 598 L178 622 Q78 642 -9 630 L10 440Z",
            w,
        )
        line("M171 355 Q198 392 177 498 L168 549 L192 598 L178 622 Q78 642 0 630", 4)
        path(
            "M181 417 L162 516 L120 561 L166 536 L171 497Z M176 581 L119 544 L156 581 L118 573 L177 607 L134 606 L122 611 L165 615 L81 625 L177 619 L188 597Z M146 350 L96 409 L134 382 L104 453 L160 366Z",
            h,
        )
        path(
            "M92 589 L177 616 L111 611 L132 609Z M166 551 L142 561 L182 578Z M162 374 L124 433 L167 396Z",
            k,
        )
        line(
            "M121 417 Q119 448 87 482 M160 457 L158 521 M179 604 L112 580 M162 621 L153 630",
            1.2,
        )
        path(
            "M65 142 L114 166 L231 214 L212 254 L236 265 L185 327 L193 340 L26 403 L-3 354 L7 305 Q81 212 65 142Z",
            k,
            3,
        )
        line("M79 162 L215 219 L197 255 L219 269 L172 325 L176 334 L38 387", 5, w)
        line("M88 177 L200 223 L178 254 L205 271 L158 324 L31 374", 2, w)
        path(
            "M92 183 Q109 220 60 274 L133 226 L98 259 L150 216 L130 219 L170 209Z",
            mix(k, w, 0.17),
        )
        path("M63 166 Q74 204 9 297 L21 300 Q86 204 63 166", w)
        c.restore()
    path("M-47 233 Q0 218 47 233 L0 314Z", k, 3)
    line("M-41 243 Q0 229 41 243", 3, w)
    star(0, 259, 9, r)
    # Ink ribbon tails
    for j in [-1, 1]:
        c.save()
        c.scale(j, 1)
        c.rotate(j * 4 + 3 * sin(t * 2.3 + j), 0, 330)
        path(
            "M12 334 L52 345 Q65 407 129 487 L81 469 L60 537 L16 411 L24 420 L6 367Z",
            r,
            4,
        )
        path(
            "M20 342 L44 346 L92 447 L54 411 L76 474 L20 390Z M57 480 L65 507 L75 470Z",
            k,
        )
        line("M92 466 L76 445 L84 462 M40 446 L53 482", 2)
        path("M4 318 L97 274 Q124 260 126 292 L138 380 L129 393 L24 354Z", r, 4)
        path(
            "M28 330 L99 298 L59 325 L101 317 L43 337 L60 335 L88 349 L25 342Z M72 368 Q124 359 132 386 L124 391Z",
            k,
        )
        path("M68 293 L99 280 L87 293 L76 295 L79 291 L56 303Z", g)
        line("M126 374 L115 293 L110 288 M75 350 L109 359", 1.5)
        c.restore()
    path("M-23 311 L17 308 L31 321 L23 360 L-19 363 L-31 351Z", k, 4)
    path("M-20 314 L17 311 L24 320 L14 352 L-25 350Z", r)
    star(-1, 332, 14, w)
    line("M2 374 L-6 569 M8 409 L6 513", 1)
    c.restore()
    # Bob, neck shadow
    drift = sin(2.91 * t)
    path(
        "M-192 -25 C-218 -148 -97 -230 -19 -214 C93 -235 218 -174 190 5 L201 116 L169 99 L181 149 L127 121 L138 150 L94 133 L63 175 L31 132 L-50 160 L-85 132 L-110 156 L-128 127 L-167 147 L-158 123 L-211 147Z",
        k,
        5,
    )
    for j in [-1, 1]:
        c.save()
        c.scale(j, 1)
        c.rotate(4 * sin(t * 2 + j), 164, -30)
        path(
            "M138 -102 Q211 -54 190 19 Q190 88 224 104 L201 98 L216 135 L169 108 L191 136 L132 110 L143 56Z",
            w,
            3,
        )
        path(
            "M165 -52 Q196 51 203 66 L191 52 Q185 103 211 128 L157 95 L172 120 L126 92Z",
            k,
        )
        line(
            "M182 -49 Q209 18 193 32 M186 -13 Q196 96 235 90 M182 102 Q192 154 211 154",
            1.5,
        )
        c.restore()
    # skin and temple
    path(
        "M0 -174 C-130 -173 -160 -92 -148 25 C-140 96 -41 130 -16 147 Q-1 154 16 147 C48 130 140 94 148 25 C164 -79 120 -183 0 -174Z",
        w,
        4,
    )
    path(
        "M-149 -9 Q-141 94 -26 141 Q-110 97 -113 62 L-104 75 L-119 -41 L-93 -56 L-103 -27 L-54 -65 L-57 -41 L-29 -83 L72 20 L33 -73 L111 -36 L120 51 L143 30 L148 -81 L40 -194 L-134 -151Z",
        h,
    )
    path("M-2 51 L-5 61 L2 63Z", k)
    line("M-3 65 L1 66", 1)
    oval(1, 111 + mouth * 9, 7, 1.5, h)
    y = 97 - 7 * m
    sy = 97 + 9 * m
    p = (
        s.Path()
        .moveTo(-21, y)
        .quadTo(0, sy - mouth * 17, 21, y - 1)
        .quadTo(3, sy + mouth * 36, -21, y)
    )
    path(p, k, 2.4)
    if mouth > 0.34:
        oval(0, 98 + mouth * 10, 9 * mouth, 5 * mouth, r)
    for j in [-1, 1]:
        c.save()
        c.scale(j, 1)
        c.save()
        c.rotate(-m * 10, 77, -56)
        path("M36 -50 Q67 -76 112 -57 Q68 -68 43 -48Z", k)
        c.restore()
        # lower lid and blush
        oval(92, 49, 24, 4, g)
        line(
            "M68 58 L74 44 M75 57 L81 43 M82 56 L88 42 M90 56 L96 42 M98 55 L104 41 M106 54 L112 40",
            1,
            r,
        )
        if j == 1:
            oval(63, 52, 2.4, 2.3, k)
        c.translate(80, 0)
        if e < 0.074:
            c.translate(0, 15)
            c.scale(1, -1 if m > 0.6 else 1)
            path(
                "M-44 2 Q12 15 43 -8 L53 -14 L49 -6 L61 -8 L42 0 L50 2 L30 4 Q-6 13 -44 2",
                k,
            )
            line("M-36 -4 Q-10 2 16 -4 M25 5 L34 10 M16 6 L23 12 M31 2 L46 7", 1.6)
            c.restore()
            continue
        dy = 17 * (1 - e)
        top = dy - 49 * e
        rim = (
            s.Path()
            .moveTo(-44, dy + 4)
            .cubicTo(-34, top, 28, top, 43, dy - 9 * e)
            .quadTo(18, dy + 59 * e + 6, -44, dy + 4)
        )
        if e > 0.01:
            path(rim, w)
            c.save()
            c.clipPath(rim, doAntiAlias=True)
            c.translate(12 * gaze * j, 0)
            oval(0, -4, 32, 40, k)
            oval(0, -4, 29, 36, r)
            oval(0, -15, 29, 28, b)
            oval(0, 0, 18, 22, r)
            oval(0, -4, 12, 21, k)
            oval(0, -5, 3, 9, r)
            path("M-25 16 Q0 32 25 16 Q3 48 -25 16", g)
            for i in range(19):
                a = i * 0.28
                x, y = cos(a), sin(a)
                c.drawLine(x * 23, y * 28, x * 27, y * 32, paint(k, 0.9))
            c.scale(j, 1)
            star(-17, -14, 10, w)
            oval(-10, -22, 3, 4, w)
            oval(21, 7, 6, 5, w)
            star(8, 24, 5, w)
            oval(-19, 11, 2.5, 3, w)
            c.restore()
        c.save()
        c.translate(0, dy)
        c.scale(1, 0.15 + 0.85 * e)
        path(
            "M-44 5 C-39 -30 17 -59 49 -17 L60 -22 L46 -6 L36 9 L38 -9 C18 -46 -29 -28 -44 5Z M23 -34 L39 -39 L32 -31 L47 -35 L41 -25 L56 -28 L44 -15Z",
            k,
        )
        line(
            "M-43 -7 Q-17 -52 27 -40 M-35 -26 L-26 -32 M8 -35 L15 -44 M-2 -34 L-1 -42 M34 -16 L45 -6",
            1.5,
        )
        c.restore()
        if e < 0.6:
            line(rim, 1.5)
        c.save()
        c.translate(0, dy + 28 * e)
        path("M-21 -2 Q11 4 32 -12 Q16 4 -21 -2 M21 -6 L29 0 L24 -7 L35 -4 L29 -11Z", k)
        c.restore()
        c.restore()
    # Crown
    path(
        "M-182 30 C-234 -124 -117 -231 -15 -217 C46 -234 171 -199 187 -88 L198 -9 L164 65 L130 -38 Q57 -65 -4 -126 L-75 -92 L-158 -11Z",
        w,
        4,
    )
    path(
        "M-35 -211 Q-10 -221 2 -216 C104 -241 204 -134 183 -46 L106 -119 L120 -94 L53 -122 L67 -98 L20 -129Z",
        k,
    )
    line("M26 -214 Q111 -217 159 -118 M67 -216 Q117 -208 149 -153", 2, w)
    for j in [-1, 1]:
        c.save()
        c.scale(j, 1)
        c.rotate(2 * sin(2 * t + j), 156, -77)
        path(
            "M161 -133 Q215 5 148 117 L146 92 L116 135 Q155 62 109 -69 L135 -50 L128 -100Z",
            w,
            3,
        )
        path(
            "M139 -58 Q170 38 129 111 L142 72 L126 28 L140 45 L126 -37Z M182 -66 L193 -43 L169 63 L163 19Z",
            k,
        )
        path("M166 -79 L181 -43 L158 -53 L162 -40 L146 -62Z", h)
        line(
            "M155 -83 Q188 -10 137 131 M166 -90 L177 -74 M153 -39 L160 -12 M124 -35 Q130 13 116 27",
            1.3,
        )
        c.restore()
    path(
        "M-32 -205 Q-138 -189 -188 -43 Q-140 -76 -116 -113 L-135 -70 Q-82 -96 -54 -171Z",
        k,
    )
    c.save()
    c.rotate(1.8 * drift, -25, -178)
    path(
        "M-47 -201 Q-124 -140 -116 -22 L-95 -55 L-100 -24 Q-39 -66 -35 -127 Q-33 -50 54 1 Q17 -54 28 -118 L-13 -201",
        w,
        3,
    )
    path(
        "M-34 -155 Q-35 -75 19 -40 L5 -64 L40 -15 Q-31 -65 -34 -155 M-72 -137 Q-76 -65 -105 -49 Q-81 -72 -72 -137",
        k,
    )
    line(
        "M-82 -175 Q-140 -110 -123 -2 M-49 -139 Q-38 -57 -77 -28 M-38 -121 Q-39 -53 30 7 M-9 -136 Q-7 -68 19 -50",
        1.5,
    )
    path(
        "M-59 -206 C21 -255 9 -101 152 -64 L109 -59 L141 -27 Q25 -56 -14 -162 Q-23 -203 -59 -206",
        w,
        3,
    )
    path(
        "M-31 -212 Q6 -219 41 -153 L22 -165 Q61 -102 111 -83 L82 -88 L107 -72 Q26 -100 -8 -190Z",
        k,
    )
    line("M-30 -205 Q5 -202 39 -127 M46 -124 L54 -113", 2, w)
    line(
        "M-16 -193 Q20 -62 125 -45 M70 -99 L106 -79 M36 -107 L46 -96 M-88 -106 L-96 -83 M-92 -106 L-97 -94",
        1.4,
    )
    path(
        "M-160 -70 L-142 -88 L-141 -81 L-126 -90 L-129 -77 L-144 -70 L-141 -76Z M73 -153 L110 -130 L105 -141 L128 -122 L145 -115 L115 -120 L118 -112 L89 -124 L92 -129Z",
        w,
    )
    c.restore()
    # Clip and cowlick
    for q in ["M-183 -92 L-117 -123", "M-162 -136 L-135 -77"]:
        line(q, 16, k)
        line(q, 11, r)
        line(q, 2, w)
    star(-149, -107, 7, w)
    c.save()
    c.rotate(4 * drift, -34, -203)
    path(
        "M-29 -200 Q-85 -211 -92 -250 Q-63 -222 -29 -210 Q-28 -246 12 -255 Q-18 -242 -29 -200",
        w,
        2,
    )
    c.restore()
