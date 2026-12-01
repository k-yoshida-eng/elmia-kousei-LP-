import math, re, pathlib

HERE = pathlib.Path(__file__).parent
FONT = 'font-family="IPAPMincho, IPAMincho, serif"'
ARROW = ('<defs><marker id="ar" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">'
         '<path d="M0,0 L8,4 L0,8 z"/></marker></defs>')


def svg(w, h, body, fs=12):
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" {FONT} font-size="{fs}">'
            + ARROW + body + '</svg>')


def fig(s):
    return '<div class="fig">' + s + '</div>'


def T(x, y, t, a='middle', fs=None, it=False):
    f = f' font-size="{fs}"' if fs else ''
    st = ' font-style="italic"' if it else ''
    return f'<text x="{x}" y="{y}" text-anchor="{a}"{f}{st}>{t}</text>'


def L(x1, y1, x2, y2, w=1, dash=None, arrow=False):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    a = ' marker-end="url(#ar)"' if arrow else ''
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#000" stroke-width="{w}"{d}{a}/>'


def hatch(x1, y1, x2, y2, side='left', n=8):
    # short hatch lines for walls/ceilings
    out = []
    if x1 == x2:  # vertical wall
        for i in range(n + 1):
            y = y1 + (y2 - y1) * i / n
            dx = -8 if side == 'left' else 8
            out.append(L(x1, y, x1 + dx, y + 8, 0.8))
    else:
        for i in range(n + 1):
            x = x1 + (x2 - x1) * i / n
            out.append(L(x, y1, x + 8, y1 - 8, 0.8))
    return ''.join(out)


def fig_rod():
    b = []
    b.append(L(50, 30, 50, 170, 1.6) + hatch(50, 30, 50, 170, 'left', 10))
    b.append(L(50, 25, 400, 25, 1.6) + hatch(50, 25, 400, 25, n=24))
    b.append('<rect x="56" y="112" width="320" height="12" fill="#ddd" stroke="#000"/>')
    b.append('<circle cx="56" cy="118" r="5" fill="#fff" stroke="#000" stroke-width="1.4"/>')
    sx = 56 + 320 * 0.75
    b.append(L(sx, 25, sx, 112, 1.2))
    b.append(T(sx + 8, 70, '糸', 'start'))
    b.append(L(56, 145, 376, 145, 0.8) + L(56, 139, 56, 151, 0.8) + L(376, 139, 376, 151, 0.8))
    b.append(T(216, 160, 'L', it=True))
    b.append(L(56, 95, sx, 95, 0.8, '3,2'))
    b.append(f'<text x="{(56 + sx) / 2}" y="90" text-anchor="middle"><tspan font-size="10">3</tspan><tspan font-size="10">/</tspan><tspan font-size="10">4</tspan> <tspan font-style="italic">L</tspan></text>')
    b.append(T(66, 190, 'ちょうつがい', 'start', 11))
    b.append(L(60, 180, 58, 126, 0.6))
    return fig(svg(430, 200, ''.join(b)))


def resistor_h(x, y, w=50, h=14):
    return f'<rect x="{x}" y="{y - h / 2}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="1.3"/>'


def resistor_v(x, y, w=14, h=50):
    return f'<rect x="{x - w / 2}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="1.3"/>'


def fig_circuit():
    b = []
    # loop: left x=60, right parallel x=260 and 340, top y=40, bottom y=180
    b.append(L(60, 40, 340, 40, 1.3) + L(60, 180, 340, 180, 1.3))
    b.append(L(60, 40, 60, 98, 1.3) + L(60, 122, 60, 180, 1.3))
    # battery (long line +, short line -)
    b.append(L(40, 98, 80, 98, 2) + L(50, 110, 70, 110, 4) + L(60, 110, 60, 122, 1.3))
    b.append(T(30, 114, '12 V', 'end'))
    b.append(resistor_h(130, 40) + T(155, 30, '4.0 Ω'))
    for x, lab in ((260, '6.0 Ω'), (340, '3.0 Ω')):
        b.append(L(x, 40, x, 85, 1.3) + resistor_v(x, 85) + L(x, 135, x, 180, 1.3))
        b.append(T(x + 12, 114, lab, 'start'))
    b.append('<circle cx="260" cy="40" r="2.5"/><circle cx="260" cy="180" r="2.5"/>')
    return fig(svg(400, 200, ''.join(b)))


def fig_spring():
    b = []
    fy = 150
    b.append(L(40, 40, 40, fy, 1.6) + hatch(40, 40, 40, fy, 'left', 8))
    b.append(L(40, fy, 600, fy, 1.6))
    b.append(f'<rect x="330" y="{fy}" width="270" height="10" fill="url(#hp)" stroke="none"/>')
    b.append('<defs><pattern id="hp" width="6" height="6" patternUnits="userSpaceOnUse"><path d="M0,6 L6,0" stroke="#000" stroke-width="0.7"/></pattern></defs>')
    # spring zigzag 40->170 at y=125
    pts = [(40, 125), (55, 125)]
    n = 10
    for i in range(n):
        x = 55 + (165 - 55) * (i + 0.5) / n
        pts.append((x, 113 if i % 2 == 0 else 137))
    pts += [(165, 125), (175, 125)]
    b.append('<polyline points="' + ' '.join(f'{x},{y}' for x, y in pts) + '" fill="none" stroke="#000" stroke-width="1.2"/>')
    b.append(f'<rect x="175" y="{fy - 44}" width="44" height="44" fill="#eee" stroke="#000" stroke-width="1.3"/>')
    b.append(T(197, fy - 16, 'm', it=True))
    b.append(L(330, fy - 4, 330, fy + 22, 0.8, '3,2'))
    b.append(T(330, fy + 36, 'P'))
    b.append(T(185, fy + 30, 'なめらか'))
    b.append(T(465, fy + 30, 'あらい（動摩擦係数 μ）'))
    return fig(svg(620, 200, ''.join(b)))


def panel(fn, label, xl, yl, w=150, h=120, dashed=None, ymin=0.0, ymax=1.1, xmax=1.0, ticks=None, xlabel_end=None):
    ox, oy = 26, h - 22 if ymin >= 0 else h / 2
    pw, ph = w - ox - 18, (h - 40) if ymin >= 0 else (h - 30) / 2
    b = []
    if ymin >= 0:
        oy = h - 22
        b.append(L(ox, oy, ox + pw + 10, oy, 1, arrow=True) + L(ox, oy, ox, oy - ph - 12, 1, arrow=True))
        sy = ph / ymax
    else:
        oy = h / 2
        b.append(L(ox, oy, ox + pw + 10, oy, 1, arrow=True) + L(ox, h - 6, ox, 8, 1, arrow=True))
        sy = (ph - 6) / 1.0
    sx = pw / xmax
    pts = []
    for i in range(121):
        x = xmax * i / 120
        y = fn(x)
        if y is None:
            continue
        pts.append(f'{ox + x * sx:.1f},{oy - y * sy:.1f}')
    b.append('<polyline points="' + ' '.join(pts) + '" fill="none" stroke="#000" stroke-width="1.7"/>')
    b.append(T(ox + pw + 12, oy + 14, xl, 'end', 11, True))
    b.append(T(ox - 4, 16, yl, 'end', 11, True))
    b.append(T(ox - 4, oy + 12, 'O', 'end', 10))
    if ticks:
        for tx, tl in ticks:
            X = ox + tx * sx
            b.append(L(X, oy - 3, X, oy + 3, 0.8) + T(X, oy + 14, tl, fs=10, it=True))
    s = svg(w, h, ''.join(b), 11)
    return f'<div><div style="font-family:IPAPMincho">{label}</div>{s}</div>'


def fig_vx():
    fns = [
        ('①', lambda x: 1 - x),
        ('②', lambda x: (1 - x) ** 2),
        ('③', lambda x: math.sqrt(max(0, 1 - x))),
        ('④', lambda x: 1 - x ** 2),
    ]
    # ④ is also concave; differs from ③ by slope shape (flat start vs vertical end)
    return '<div class="graphs g4">' + ''.join(panel(f, l, 'x', 'v') for l, f in fns) + '</div>'


def fig_wave():
    w, h = 440, 150
    ox, oy = 40, 75
    lam = 160
    b = [L(ox, oy, w - 20, oy, 1, arrow=True), L(ox, h - 10, ox, 10, 1, arrow=True)]
    pts = []
    for i in range(0, 361):
        x = i
        y = 45 * math.sin(2 * math.pi * x / lam)
        pts.append(f'{ox + x:.1f},{oy - y:.1f}')
    b.append('<polyline points="' + ' '.join(pts) + '" fill="none" stroke="#000" stroke-width="1.7"/>')
    b.append(T(w - 20, oy + 16, 'x', 'end', 12, True) + T(ox - 6, 18, 'y', 'end', 12, True) + T(ox - 6, oy + 14, 'O', 'end'))
    b.append(L(ox + 250, 25, ox + 320, 25, 1.2, arrow=True) + T(ox + 285, 18, '波の進む向き', fs=11))
    b.append(L(ox, oy - 45, ox + 40, oy - 45, 0.6, '3,2') + T(ox - 6, oy - 41, 'A', 'end', 11, True))
    b.append(T(ox - 6, oy + 49, '−A', 'end', 11, True) + L(ox, oy + 45, ox + 120, oy + 45, 0.6, '3,2'))
    return fig(svg(w, h, ''.join(b)))


def fig_yt():
    s = lambda f: (lambda x: f(x))
    fns = [
        ('①', lambda x: math.sin(2 * math.pi * x)),
        ('②', lambda x: math.cos(2 * math.pi * x)),
        ('③', lambda x: -math.sin(2 * math.pi * x)),
        ('④', lambda x: -math.cos(2 * math.pi * x)),
    ]
    return '<div class="graphs g4">' + ''.join(
        panel(f, l, 't', 'y', ymin=-1, xmax=1.5, ticks=[(1, 'T')]) for l, f in fns) + '</div>'


def fig_doppler():
    b = []
    b.append(L(20, 110, 520, 110, 1.2))
    b.append(L(500, 30, 500, 110, 1.8) + hatch(500, 30, 500, 110, 'right', 8))
    b.append(T(512, 25, '壁', 'start'))
    b.append('<circle cx="70" cy="90" r="9" fill="#fff" stroke="#000" stroke-width="1.3"/>' + L(70, 99, 70, 110, 1.3))
    b.append(T(70, 130, '観測者O'))
    b.append('<rect x="240" y="78" width="30" height="24" fill="#eee" stroke="#000" stroke-width="1.3"/>')
    b.append(T(255, 130, '音源S'))
    b.append(L(275, 70, 345, 70, 1.4, arrow=True) + T(310, 62, 'u', it=True))
    return fig(svg(560, 140, ''.join(b)))


def fig_young():
    b = []
    b.append(L(150, 20, 150, 78, 2) + L(150, 86, 150, 114, 2) + L(150, 122, 150, 180, 2))
    b.append(L(420, 20, 420, 180, 2) + T(432, 30, 'スクリーン', 'start', 11))
    for y in (60, 100, 140):
        b.append(L(40, y, 140, y, 1, arrow=True))
    b.append(T(60, 45, '単色光', fs=11))
    b.append(T(140, 80, 'S₁', 'end', 11) + T(140, 128, 'S₂', 'end', 11))
    b.append(L(165, 82, 165, 118, 0.8) + T(172, 104, 'd', 'start', 12, True))
    b.append(L(150, 195, 420, 195, 0.8) + L(150, 189, 150, 201, 0.8) + L(420, 189, 420, 201, 0.8))
    b.append(T(285, 190, 'L', fs=12, it=True))
    return fig(svg(520, 210, ''.join(b)))


def fig_rail():
    b = []
    b.append(L(70, 50, 500, 50, 2) + L(70, 190, 500, 190, 2))
    b.append(L(70, 50, 70, 95, 1.3) + resistor_v(70, 95) + L(70, 145, 70, 190, 1.3))
    b.append(T(56, 124, 'R', 'end', 13, True))
    b.append('<circle cx="70" cy="50" r="3"/><circle cx="70" cy="190" r="3"/>')
    b.append(T(70, 40, 'a') + T(70, 210, 'b'))
    b.append('<rect x="294" y="40" width="12" height="160" fill="#ccc" stroke="#000"/>')
    b.append(L(312, 120, 380, 120, 1.6, arrow=True) + T(346, 112, 'v', it=True))
    b.append(L(450, 54, 450, 186, 0.8) + T(460, 125, 'l', 'start', 13, True))
    for x in range(110, 500, 40):
        for y in (75, 120, 165):
            if 280 < x < 320 or 330 < x < 400 and y == 120 or x > 430 and y == 120:
                continue
            b.append(f'<circle cx="{x}" cy="{y}" r="6" fill="none" stroke="#000" stroke-width="0.8"/><circle cx="{x}" cy="{y}" r="1.6"/>')
    b.append(T(520, 125, '磁場 B（紙面の裏から表）', 'start', 11))
    return fig(svg(690, 220, ''.join(b)))


def fig_vt():
    fns = [
        ('①', lambda x: math.exp(-3 * x)),
        ('②', lambda x: max(0, 1 - 1.4 * x)),
        ('③', lambda x: 1.0),
        ('④', lambda x: max(0, 1 - (1.4 * x) ** 2)),
    ]
    return '<div class="graphs g4">' + ''.join(panel(f, l, 't', 'v') for l, f in fns) + '</div>'


def macros(s):
    s = re.sub(r'\[\[(.+?)\|(.+?)\]\]', r'<span class="fr"><span>\1</span><span>\2</span></span>', s)
    return s


tpl = (HERE / 'exam.tpl.html').read_text()
for k, f in {'ROD': fig_rod, 'CIRCUIT': fig_circuit, 'SPRING': fig_spring, 'VX': fig_vx, 'WAVE': fig_wave,
             'YT': fig_yt, 'DOPPLER': fig_doppler, 'YOUNG': fig_young, 'RAIL': fig_rail, 'VT': fig_vt}.items():
    tpl = tpl.replace('{{FIG_' + k + '}}', f())
(HERE / 'exam.html').write_text(macros(tpl))
for n in ('answer',):
    p = HERE / (n + '.tpl.html')
    if p.exists():
        (HERE / (n + '.html')).write_text(macros(p.read_text()))
print('ok')
