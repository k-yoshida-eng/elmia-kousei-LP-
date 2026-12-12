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


def fig_incline():
    b = []
    x0, y0, x1 = 60, 150, 360
    th = math.radians(28)
    y1 = y0 - (x1 - x0) * math.tan(th)
    b.append(L(30, y0, 400, y0, 1.4) + hatch(30, y0 + 8, 400, y0 + 8, n=30))
    b.append(poly([(x0, y0), (x1, y1), (x1, y0)], 1.4))
    # block on slope at 60%
    t = 0.6; bx, by = x0 + (x1 - x0) * t, y0 - (x1 - x0) * t * math.tan(th)
    c, s = math.cos(th), math.sin(th)
    w, h = 40, 26
    pts = [(bx, by), (bx + w * c, by - w * s), (bx + w * c - h * s, by - w * s - h * c), (bx - h * s, by - h * c), (bx, by)]
    b.append('<polygon points="' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts[:-1]) + '" fill="#eee" stroke="#000" stroke-width="1.3"/>')
    b.append(f'<path d="M{x0 + 45},{y0} A45,45 0 0,0 {x0 + 45 * c:.1f},{y0 - 45 * s:.1f}" fill="none" stroke="#000"/>')
    b.append(T(x0 + 56, y0 - 7, 'θ', 'start', 13, True))
    return fig(svg(430, 170, ''.join(b)))


def fig_pv():
    W, H = 330, 250; ox, oy = 50, 215; sx, sy = 70, 55
    P = lambda v, p: (ox + v * sx, oy - p * sy)
    b = [L(ox, oy, ox + 3.8 * sx, oy, 1, arrow=True), L(ox, oy, ox, oy - 3.6 * sy, 1, arrow=True)]
    A, C, B = P(1, 1), P(1, 3), P(3, 1)
    b.append(f'<polygon points="{A[0]},{A[1]} {C[0]},{C[1]} {B[0]},{B[1]}" fill="#f2f2f2" stroke="#000" stroke-width="1.7"/>')
    for (p1, p2) in ((A, C), (C, B), (B, A)):
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        dx, dy = (p2[0] - p1[0]), (p2[1] - p1[1]); n = math.hypot(dx, dy)
        b.append(L(mx - dx / n * 8, my - dy / n * 8, mx + dx / n * 8, my + dy / n * 8, 1.6, arrow=True))
    for pt, lab, dx, dy in ((A, 'A', -12, 16), (C, 'C', -12, -4), (B, 'B', 8, 16)):
        b.append(f'<circle cx="{pt[0]}" cy="{pt[1]}" r="3"/>' + T(pt[0] + dx, pt[1] + dy, lab, fs=12))
    b.append(L(ox, C[1], C[0], C[1], 0.7, '3,3') + L(ox, A[1], A[0], A[1], 0.7, '3,3'))
    b.append(L(A[0], A[1], A[0], oy, 0.7, '3,3') + L(B[0], B[1], B[0], oy, 0.7, '3,3'))
    b.append(T(ox - 6, A[1] + 4, 'p₀', 'end', 12, True) + T(ox - 6, C[1] + 4, '3p₀', 'end', 12, True))
    b.append(T(A[0], oy + 16, 'V₀', fs=12, it=True) + T(B[0], oy + 16, '3V₀', fs=12, it=True))
    b.append(T(ox + 3.8 * sx, oy + 16, '体積', 'end', 11) + T(ox + 6, oy - 3.6 * sy - 2, '圧力', 'start', 11))
    b.append(T(ox - 6, oy + 14, 'O', 'end', 10))
    return fig(svg(W, H, ''.join(b)))


def fig_proj():
    W, H = 560, 210; fy = 180
    b = [L(20, fy, 540, fy, 1.5) + hatch(20, fy + 8, 540, fy + 8, n=40)]
    b.append('<rect x="20" y="60" width="70" height="120" fill="#eee" stroke="#000" stroke-width="1.3"/>')
    b.append('<circle cx="90" cy="54" r="6" fill="#fff" stroke="#000" stroke-width="1.3"/>')
    b.append(L(98, 54, 150, 54, 1.4, arrow=True) + T(125, 46, 'v₀', fs=12, it=True))
    # trajectory: first parabola from (90,54) to x1 at floor; then bounce smaller
    g = 126.0  # px drop
    x1 = 90 + 170
    pts = [(90 + 170 * t, 54 + g * t * t) for t in [i / 40 for i in range(41)]]
    b.append(poly(pts, 1.1, '4,3'))
    e = 0.6; span = 170 * 2 * e
    pts2 = [(x1 + span * t, fy - 4 * (e * e * g) * t * (1 - t)) for t in [i / 40 for i in range(41)]]
    b.append(poly(pts2, 1.1, '4,3'))
    b.append(L(110, 60, 110, fy, 0.8) + L(104, 60, 116, 60, 0.8) + L(104, fy, 116, fy, 0.8) + T(118, 125, 'h', 'start', 13, True))
    b.append(T(90, fy + 18, 'O', fs=12) + T(x1, fy + 18, '1回目', fs=11) + T(x1 + span, fy + 18, '2回目', fs=11))
    return fig(svg(W, H, ''.join(b)))


def seg_panel(segs, label, xl, yl, w=150, h=130, dashed=None):
    ox, oy = 26, h / 2
    pw, ph = w - ox - 18, h / 2 - 12
    b = [L(ox, oy, ox + pw + 10, oy, 1, arrow=True), L(ox, h - 6, ox, 8, 1, arrow=True)]
    for sg in segs:
        b.append(poly([(ox + x * pw, oy - y * ph) for x, y in sg], 1.7))
    if dashed is not None:
        b.append(L(ox, oy - dashed * ph, ox + pw, oy - dashed * ph, 0.8, '4,3'))
    b.append(T(ox + pw + 12, oy + 14, xl, 'end', 11, True) + T(ox - 4, 16, yl, 'end', 11, True) + T(ox - 4, oy + 12, 'O', 'end', 10))
    return f'<div><div style="font-family:IPAPMincho">{label}</div>{svg(w, h, "".join(b), 11)}</div>'


def fig_vyt():
    e = 0.6
    t1 = 0.30                     # first impact time (vy from 0 to -1)
    t2 = t1 + 2 * e * t1          # second impact
    good = [[(0, 0), (t1, -1)], [(t1, e), (t2, -e)], [(t2, e * e), (t2 + 0.06, e * e - 0.06 / t1)]]
    elastic = [[(0, 0), (t1, -1)], [(t1, 1), (t1 + 2 * t1 * 0.98, -0.98)]]
    slower = [[(0, 0), (t1, -1)], [(t1, e), (t1 + 2 * e * t1 * 1.6, -e)]]
    flipped = [[(0, 0), (t1, 1)], [(t1, -e), (t2, e)], [(t2, -e * e), (t2 + 0.06, -e * e + 0.06 / t1)]]
    opts = [('①', elastic), ('②', slower), ('③', flipped), ('④', good)]
    return '<div class="graphs g4">' + ''.join(seg_panel(s, l, 't', 'vy') for l, s in opts) + '</div>'


def fig_tube():
    b = []
    b.append(L(200, 30, 200, 230, 1.6) + L(240, 30, 240, 230, 1.6) + L(200, 230, 240, 230, 1.6))
    b.append('<rect x="201" y="120" width="38" height="109" fill="#dde" stroke="none"/>')
    b.append(L(200, 120, 240, 120, 1.2) + T(250, 124, '水面', 'start', 11))
    b.append('<rect x="205" y="6" width="30" height="14" fill="#fff" stroke="#000" stroke-width="1.2"/>' + T(250, 17, 'スピーカー', 'start', 11))
    b.append(L(180, 30, 180, 120, 0.8, arrow=True) + L(170, 30, 190, 30, 0.8) + T(172, 80, '管口から', 'end', 10) + T(172, 94, '水面まで', 'end', 10))
    b.append(L(240, 230, 330, 230, 1).replace('#000', '#fff'))
    b.append(T(250, 40, '管口', 'start', 11))
    return fig(svg(420, 240, ''.join(b)))


def fig_rc():
    b = []
    b.append(L(60, 40, 380, 40, 1.3) + L(60, 170, 380, 170, 1.3))
    b.append(L(60, 40, 60, 92, 1.3) + L(40, 92, 80, 92, 2) + L(50, 104, 70, 104, 4) + L(60, 104, 60, 170, 1.3))
    b.append(T(30, 104, 'E', 'end', 13, True))
    b.append(resistor_h(150, 40) + T(175, 30, 'R', fs=13, it=True))
    # switch on top right segment: gap from 270 to 300
    b.append(L(240, 40, 268, 40, 1.3).replace('#000', '#fff') + '<circle cx="268" cy="40" r="3" fill="#fff" stroke="#000"/><circle cx="302" cy="40" r="3" fill="#fff" stroke="#000"/>')
    b.append('<line x1="268" y1="40" x2="300" y2="22" stroke="#000" stroke-width="1.3"/>' + T(285, 16, 'S', fs=12))
    b.append(f'<rect x="266" y="36" width="38" height="8" fill="#fff" stroke="none"/>')
    b.append('<circle cx="268" cy="40" r="3" fill="#fff" stroke="#000"/><circle cx="302" cy="40" r="3" fill="#fff" stroke="#000"/><line x1="268" y1="40" x2="300" y2="22" stroke="#000" stroke-width="1.3"/>')
    b.append(L(380, 40, 380, 98, 1.3) + L(360, 98, 400, 98, 2) + L(360, 112, 400, 112, 2) + L(380, 112, 380, 170, 1.3))
    b.append(T(410, 110, 'C', 'start', 13, True))
    return fig(svg(450, 190, ''.join(b)))


def fig_vc():
    fns = [
        ('①', lambda x: 1 - math.exp(-4 * x)),
        ('②', lambda x: min(1, 1.6 * x)),
        ('③', lambda x: math.exp(-4 * x)),
        ('④', lambda x: 1 / (1 + math.exp(-12 * (x - 0.4)))),
    ]
    out = []
    for l, f in fns:
        s = panel(f, l, 't', 'V', ymax=1.25)
        # add dashed V=E line: y = oy - 1*sy ; replicate panel geometry
        h = 120; oy = h - 22; ph = h - 40; sy = ph / 1.25
        s = s.replace('</svg>', L(26, oy - sy, 150 - 18, oy - sy, 0.8, '4,3') + T(22, oy - sy + 4, 'E', 'end', 10, True) + '</svg>')
        out.append(s)
    return '<div class="graphs g4">' + ''.join(out) + '</div>'


def fig_mag():
    b = []
    b.append('<rect x="180" y="20" width="250" height="180" fill="none" stroke="#000" stroke-dasharray="5,3"/>')
    for x in range(205, 430, 40):
        for y in range(45, 200, 40):
            b.append(f'<circle cx="{x}" cy="{y}" r="6" fill="none" stroke="#000" stroke-width="0.8"/><circle cx="{x}" cy="{y}" r="1.6"/>')
    b.append('<circle cx="120" cy="170" r="5"/>' + L(128, 170, 175, 170, 1.4, arrow=True) + T(150, 162, 'v', fs=12, it=True))
    b.append(T(110, 195, '荷電粒子', fs=11) + T(305, 215, '磁場（紙面の裏から表の向き）', fs=11))
    return fig(svg(460, 225, ''.join(b)))


DIGITS = '''<div class="opts-grid c5">
<div>①　1</div><div>②　2</div><div>③　3</div><div>④　4</div><div>⑤　5</div>
<div>⑥　6</div><div>⑦　7</div><div>⑧　8</div><div>⑨　9</div><div>⓪　0</div>
</div>'''


def macros(s):
    s = s.replace('{{DIGITS}}', DIGITS)
    return re.sub(r'\[\[(.+?)\|(.+?)\]\]', r'<span class="fr"><span>\1</span><span>\2</span></span>', s)


tpl = (HERE / 'exam.tpl.html').read_text()
for k, f in {'INCLINE': fig_incline, 'PV': fig_pv, 'PROJ': fig_proj, 'VYT': fig_vyt, 'TUBE': fig_tube,
             'RC': fig_rc, 'VC': fig_vc, 'MAG': fig_mag}.items():
    tpl = tpl.replace('{{FIG_' + k + '}}', f())
(HERE / 'exam.html').write_text(macros(tpl))
p = HERE / 'answer.tpl.html'
if p.exists():
    (HERE / 'answer.html').write_text(macros(p.read_text()))
print('ok')
