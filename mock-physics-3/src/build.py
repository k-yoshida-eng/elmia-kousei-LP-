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


def resistor_h(x, y, w=50, h=14):
    return f'<rect x="{x}" y="{y - h / 2}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="1.3"/>'


def resistor_v(x, y, w=14, h=50):
    return f'<rect x="{x - w / 2}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="1.3"/>'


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




def poly(pts, w=1.7, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return '<polyline points="' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts) + f'" fill="none" stroke="#000" stroke-width="{w}"{d}/>'



def fig_tir():
    b = []
    b.append('<rect x="20" y="80" width="300" height="80" fill="#eee" stroke="none"/>')
    b.append(L(20, 80, 320, 80, 1.3))
    b.append(T(30, 40, '空気', 'start', 12) + T(30, 150, '屈折率 5/3 の物質', 'start', 12))
    b.append(L(170, 25, 170, 158, 0.9, '4,3'))
    ang = math.radians(40)
    x0 = 170 - 75 * math.tan(ang); y0 = 155
    b.append(L(x0, y0, 168, 82, 1.6, arrow=True))
    b.append(f'<path d="M170,125 A45,45 0 0 1 {170 - 45 * math.sin(ang):.1f},{80 + 45 * math.cos(ang):.1f}" fill="none" stroke="#000" stroke-width="0.9"/>')
    b.append(T(160, 140, 'θ', fs=13, it=True))
    b.append(T(178, 40, '境界面に垂直な線', 'start', 10))
    return fig(svg(340, 170, ''.join(b)))


def fig_loop():
    b = []
    cx, cy, r = 300, 125, 72
    gy = cy + r
    b.append(f'<path d="M50,35 Q150,{gy} {cx},{gy}" fill="none" stroke="#000" stroke-width="2"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#000" stroke-width="2"/>')
    b.append(L(cx, gy, 450, gy, 2))
    b.append('<circle cx="50" cy="27" r="7" fill="#fff" stroke="#000" stroke-width="1.3"/>')
    b.append(T(64, 26, 'A', 'start', 12))
    b.append(L(22, 35, 22, gy, 0.9, arrow=True) + L(22, gy, 22, 35, 0.9, arrow=True) + L(14, 35, 44, 35, 0.6, '3,3') + L(14, gy, 300, gy, 0.6, '3,3'))
    b.append(T(14, (35 + gy) / 2 + 4, 'h', 'end', 13, True))
    b.append(f'<circle cx="{cx}" cy="{cy}" r="2" fill="#000"/>' + T(cx - 8, cy + 4, 'C', 'end', 12))
    b.append(L(cx, cy, cx + r * 0.7071, cy - r * 0.7071, 0.9) + T(cx + 30, cy - 16, 'r', 'start', 13, True))
    b.append(T(cx, gy + 16, 'B', fs=12) + T(cx, cy - r - 6, 'D', fs=12))
    b.append(f'<circle cx="{cx}" cy="{gy}" r="2.5" fill="#000"/><circle cx="{cx}" cy="{cy - r}" r="2.5" fill="#000"/>')
    return fig(svg(460, gy + 24, ''.join(b)))


def fig_wedge():
    b = []
    x0, x1, xp, yb = 40, 430, 360, 118
    D = 14
    slope = D / (xp - x0)
    yt = lambda x: yb - slope * (x - x0)
    b.append(f'<rect x="{x0}" y="{yb}" width="{x1 - x0}" height="22" fill="#e8e8e8" stroke="#000" stroke-width="1.2"/>')
    b.append(f'<polygon points="{x0},{yb} {x1},{yt(x1):.1f} {x1},{yt(x1) - 20:.1f} {x0},{yb - 20}" fill="#e8e8e8" stroke="#000" stroke-width="1.2"/>')
    b.append(f'<rect x="{xp - 4}" y="{yb - D}" width="8" height="{D}" fill="#000"/>')
    for x in range(110, 320, 50):
        b.append(L(x, 14, x, 60, 1.2, arrow=True))
    b.append(T(330, 34, '単色光（波長 <tspan font-style="italic">λ</tspan>）', 'start', 11))
    b.append(T(x0 - 4, yb + 4, 'O', 'end', 12))
    b.append(L(x0, yb + 22, x0, yb + 44, 0.6, '3,3') + L(xp, yb + 22, xp, yb + 44, 0.6, '3,3'))
    b.append(L(x0, yb + 38, xp, yb + 38, 0.9, arrow=True) + L(xp, yb + 38, x0, yb + 38, 0.9, arrow=True))
    b.append(T((x0 + xp) / 2, yb + 54, 'L', fs=13, it=True))
    b.append(L(xp + 5, yb - D / 2, 446, yb - D / 2 + 22, 0.8))
    b.append(T(450, yb - D / 2 + 20, '薄い紙', 'start', 11))
    b.append(T(450, yb - D / 2 + 35, '（厚さ <tspan font-style="italic">D</tspan>）', 'start', 11))
    b.append(T(80, yb - 26, 'ガラス板', 'start', 10) + T(80, yb + 15, 'ガラス板', 'start', 10))
    return fig(svg(530, yb + 62, ''.join(b)))


def battery_v(x, y):
    return L(x - 18, y, x + 18, y, 1.6) + L(x - 9, y + 10, x + 9, y + 10, 4)


def sub(base, n):
    return f'<tspan font-style="italic">{base}</tspan><tspan font-size="9" dy="3">{n}</tspan>'


def fig_kir():
    b = []
    yt, yb = 40, 230
    xs = [80, 240, 400]
    b.append(L(xs[0], yt, xs[2], yt, 1.3) + L(xs[0], yb, xs[2], yb, 1.3))
    for x in (xs[0], xs[2]):
        b.append(L(x, yt, x, 75, 1.3) + resistor_v(x, 75) + L(x, 125, x, 160, 1.3) + battery_v(x, 160) + L(x, 170, x, yb, 1.3))
    x = xs[1]
    b.append(L(x, yt, x, 110, 1.3) + resistor_v(x, 110) + L(x, 160, x, yb, 1.3))
    b.append(f'<circle cx="{x}" cy="{yt}" r="3" fill="#000"/><circle cx="{x}" cy="{yb}" r="3" fill="#000"/>')
    b.append(T(x, yt - 8, 'P', fs=12) + T(x, yb + 17, 'Q', fs=12))
    b.append(T(xs[0] - 14, 104, sub('R', 1) + '<tspan dy="-3"> 2.0 Ω</tspan>', 'end', 12))
    b.append(T(xs[0] - 24, 169, sub('E', 1) + '<tspan dy="-3"> 12 V</tspan>', 'end', 12))
    b.append(T(xs[1] + 14, 139, sub('R', 3) + '<tspan dy="-3"> 4.0 Ω</tspan>', 'start', 12))
    b.append(T(xs[2] + 14, 104, sub('R', 2) + '<tspan dy="-3"> 2.0 Ω</tspan>', 'start', 12))
    b.append(T(xs[2] + 24, 169, sub('E', 2) + '<tspan dy="-3"> 6.0 V</tspan>', 'start', 12))
    return fig(svg(480, 255, ''.join(b)))


def fig_ac():
    b = []
    b.append(L(110, 30, 240, 30, 1.3) + L(110, 150, 240, 150, 1.3))
    b.append(L(110, 30, 110, 70, 1.3) + '<circle cx="110" cy="90" r="20" fill="#fff" stroke="#000" stroke-width="1.3"/>' + L(110, 110, 110, 150, 1.3))
    b.append('<path d="M98,90 C102,80 106,80 110,90 S118,100 122,90" fill="none" stroke="#000" stroke-width="1.3"/>')
    b.append(T(82, 94, '交流電源', 'end', 11))
    b.append(L(240, 30, 240, 55, 1.3))
    d = 'M240,55 ' + ' '.join('a9,7 0 1 1 0,14' for _ in range(5))
    b.append(f'<path d="{d}" fill="none" stroke="#000" stroke-width="1.3"/>')
    b.append(L(240, 125, 240, 150, 1.3))
    b.append(T(262, 94, 'L', 'start', 13, True) + T(278, 94, '（コイル）', 'start', 11))
    return fig(svg(360, 165, ''.join(b)))


def vi_panel(label, phase):
    w, h = 150, 110
    ox, oy = 22, h / 2
    pw, A = w - ox - 16, 34
    b = [L(ox, oy, ox + pw + 8, oy, 1, arrow=True), L(ox, h - 4, ox, 6, 1, arrow=True)]

    def curve(ph, amp, dash, wd):
        pts = [(ox + i / 160 * pw, oy - amp * math.sin(2 * math.pi * 1.5 * i / 160 + ph)) for i in range(161)]
        return poly(pts, wd, dash)
    b.append(curve(0, A, '4,3', 1.2))
    b.append(curve(phase, A * 0.7, None, 1.7))
    b.append(T(ox + pw + 10, oy + 13, 't', 'end', 11, True) + T(ox - 3, oy + 12, 'O', 'end', 10))
    return f'<div><div style="font-family:IPAPMincho">{label}</div>{svg(w, h, "".join(b), 11)}</div>'


def fig_vi():
    ps = [('①', 0), ('②', math.pi / 2), ('③', math.pi), ('④', -math.pi / 2)]
    return '<div class="graphs g4">' + ''.join(vi_panel(l, p) for l, p in ps) + '</div>'


DIGITS = '''<div class="opts-grid c5">
<div>①　1</div><div>②　2</div><div>③　3</div><div>④　4</div><div>⑤　5</div>
<div>⑥　6</div><div>⑦　7</div><div>⑧　8</div><div>⑨　9</div><div>⓪　0</div>
</div>'''


def macros(s):
    s = s.replace('{{DIGITS}}', DIGITS)
    return re.sub(r'\[\[(.+?)\|(.+?)\]\]', r'<span class="fr"><span>\1</span><span>\2</span></span>', s)



tpl = (HERE / 'exam.tpl.html').read_text()
for k, f in {'TIR': fig_tir, 'LOOP': fig_loop, 'WEDGE': fig_wedge, 'KIR': fig_kir, 'AC': fig_ac, 'VI': fig_vi}.items():
    tpl = tpl.replace('{{FIG_' + k + '}}', f())
(HERE / 'exam.html').write_text(macros(tpl))
p = HERE / 'answer.tpl.html'
if p.exists():
    (HERE / 'answer.html').write_text(macros(p.read_text()))
print('ok')
