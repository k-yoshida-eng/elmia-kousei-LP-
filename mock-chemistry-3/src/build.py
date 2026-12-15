import math, re, pathlib
HERE = pathlib.Path(__file__).parent
FONT = 'font-family="IPAPMincho, IPAMincho, serif"'
ARROW = ('<defs><marker id="ar" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">'
         '<path d="M0,0 L8,4 L0,8 z"/></marker></defs>')

def svg(w, h, body, fs=12):
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" {FONT} font-size="{fs}">' + ARROW + body + '</svg>')
def fig(s): return '<div class="fig">' + s + '</div>'
def T(x, y, t, a='middle', fs=None, it=False):
    f = f' font-size="{fs}"' if fs else ''
    st = ' font-style="italic"' if it else ''
    return f'<text x="{x}" y="{y}" text-anchor="{a}"{f}{st}>{t}</text>'
def L(x1, y1, x2, y2, w=1, dash=None, arrow=False):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    a = ' marker-end="url(#ar)"' if arrow else ''
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#000" stroke-width="{w}"{d}{a}/>'
def poly(pts, w=1.7, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return '<polyline points="' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts) + f'" fill="none" stroke="#000" stroke-width="{w}"{d}/>'

def fig_zp():
    W, H = 420, 250; ox, oy = 60, 210; pw, ph = 320, 180
    zmin, zmax = 0.2, 1.6
    Y = lambda z: oy - (z - zmin) / (zmax - zmin) * ph
    b = [L(ox, oy, ox + pw + 15, oy, 1, arrow=True), L(ox, oy, ox, oy - ph - 12, 1, arrow=True)]
    for z in (0.4, 0.6, 0.8, 1.0, 1.2, 1.4):
        b.append(L(ox - 3, Y(z), ox, Y(z), 0.8) + T(ox - 6, Y(z) + 4, f'{z:.1f}', 'end', 10))
    b.append(L(ox, Y(1.0), ox + pw, Y(1.0), 0.7, '4,3'))
    curves = {
        'A': lambda x: 1 + 0.38 * x,
        'B': lambda x: 1 - 0.45 * x + 0.62 * x * x,
        'C': lambda x: 1 - 1.55 * x + 1.55 * x * x * 1.05,
    }
    lab = {'A': 0.95, 'B': 0.95, 'C': 0.95}
    for k, f in curves.items():
        pts = [(ox + pw * i / 100, Y(f(i / 100))) for i in range(101)]
        b.append(poly(pts))
        x = 0.97; b.append(T(ox + pw * x + 12, Y(f(x)) + 4, k, 'start', 12))
    b.append(T(ox + pw + 15, oy + 18, '圧力 p', 'end', 11))
    b.append(T(ox - 6, oy - ph - 16, 'pV/nRT', 'start', 11))
    b.append(T(ox - 6, oy + 14, '0', 'end', 10))
    return fig(svg(W, H, ''.join(b)))

def fig_cock():
    b = []
    b.append('<rect x="60" y="30" width="120" height="80" rx="10" fill="#fff" stroke="#000" stroke-width="1.4"/>')
    b.append('<rect x="250" y="20" width="160" height="100" rx="10" fill="#fff" stroke="#000" stroke-width="1.4"/>')
    b.append(L(180, 70, 250, 70, 6) + L(181, 70, 249, 70, 3).replace('#000', '#fff'))
    b.append('<circle cx="215" cy="70" r="7" fill="#fff" stroke="#000" stroke-width="1.3"/>' + L(209, 64, 221, 76, 1.3))
    b.append(T(215, 55, 'コック', fs=11))
    b.append(T(120, 62, 'X　2.0 L') + T(120, 82, 'He', fs=12) + T(120, 100, '3.0×10⁵ Pa', fs=11))
    b.append(T(330, 62, 'Y　3.0 L') + T(330, 82, 'Ar', fs=12) + T(330, 100, '1.0×10⁵ Pa', fs=11))
    return fig(svg(470, 135, ''.join(b)))

def fig_energy():
    W, H = 440, 250; ox, oy = 60, 220
    b = [L(ox, oy, ox + 350, oy, 1, arrow=True), L(ox, oy, ox, 15, 1, arrow=True)]
    E = lambda e: 170 - e * 1.1   # e in kJ/mol, reactant at 0
    r, p = E(0), E(-40)
    def bump(peak, dash=None):
        pts = []
        for i in range(101):
            t = i / 100
            base = r + (p - r) * (3 * t * t - 2 * t ** 3)
            pk = (E(peak) - (r + p) / 2) * math.exp(-((t - 0.5) / 0.16) ** 2)
            pts.append((ox + 40 + 260 * t, base + pk if True else base))
        return poly(pts, 1.7, dash)
    # flat segments
    b.append(L(ox + 10, r, ox + 40, r, 1.7) + L(ox + 300, p, ox + 335, p, 1.7))
    b.append(bump(120)); b.append(bump(70, '5,3'))
    for e, lab in ((0, '0'), (-40, '−40'), (70, '70'), (120, '120')):
        b.append(L(ox - 3, E(e), ox + 330, E(e), 0.5, '2,3') + T(ox - 6, E(e) + 4, lab, 'end', 10))
    b.append(T(ox + 25, r - 6, 'A', fs=12) + T(ox + 318, p - 6, 'B', fs=12))
    b.append(T(ox + 350, oy + 16, '反応の進行', 'end', 11) + T(ox + 4, 12, 'エネルギー〔kJ/mol〕', 'start', 11))
    b.append(T(ox + 175, E(120) - 6, '触媒なし', fs=10) + T(ox + 230, E(70) + 2, '触媒あり', 'start', 10))
    return fig(svg(W, H, ''.join(b)))

def ring(cx, cy, r=26):
    pts = [(cx + r * math.cos(math.radians(90 + 60 * i)), cy - r * math.sin(math.radians(90 + 60 * i))) for i in range(7)]
    s = poly(pts, 1.3)
    # inner double bonds (alternate)
    for i in (0, 2, 4):
        a1, a2 = math.radians(90 + 60 * i), math.radians(150 + 60 * i)
        k = 0.78
        s += L(cx + k * r * math.cos(a1), cy - k * r * math.sin(a1), cx + k * r * math.cos(a2), cy - k * r * math.sin(a2), 1.1)
    return s

def fig_sal():
    b = []
    cx, cy, r = 110, 85, 28
    b.append(ring(cx, cy, r))
    # substituents: COOH at top vertex, OH at upper-right vertex
    tx, ty = cx, cy - r
    b.append(L(tx, ty, tx, ty - 16, 1.3) + T(tx, ty - 20, 'COOH', fs=11))
    ux, uy = cx + r * math.cos(math.radians(30)), cy - r * math.sin(math.radians(30))
    b.append(L(ux, uy, ux + 16, uy - 9, 1.3) + T(ux + 20, uy - 10, 'OH', 'start', 11))
    b.append(T(cx, cy + r + 20, 'サリチル酸', fs=11))
    b.append(L(185, 65, 300, 40, 1.2, arrow=True) + T(240, 38, 'メタノール，濃硫酸', fs=10))
    b.append(L(185, 105, 300, 130, 1.2, arrow=True) + T(240, 140, '無水酢酸', fs=10))
    b.append(T(320, 44, '化合物 X', 'start', 12) + T(320, 136, '化合物 Y', 'start', 12))
    return fig(svg(420, 160, ''.join(b)))

def fig_cool():
    W, H = 440, 260; ox, oy = 60, 225
    b = [L(ox, oy, ox + 360, oy, 1, arrow=True), L(ox, oy, ox, 15, 1, arrow=True)]
    # coordinates (time t px, temp y px)
    t0, y0 = ox + 10, 30
    slope1 = 1.0   # steep cooling: y increases by slope per px
    # steep line until t=170, y=?
    t1 = ox + 175; y1 = y0 + slope1 * (t1 - t0)
    tb, yb = t1, y1               # b: supercooled minimum
    tc, yc = ox + 195, y1 - 40    # c: local max
    slope2 = 0.12
    tend = ox + 340; yend = yc + slope2 * (tend - tc)
    pts = [(t0, y0), (t1 - 6, y0 + slope1 * (t1 - 6 - t0)), (tb, yb), (tb + 6, yb - 25), (tc, yc), (tend, yend)]
    b.append(poly(pts))
    # extrapolate line2 backwards to intersect line1: y = yc + slope2 (t - tc) ; y = y0 + slope1 (t - t0)
    td = (yc - slope2 * tc - y0 + slope1 * t0) / (slope1 - slope2); yd = y0 + slope1 * (td - t0)
    b.append(L(td, yd, tc, yc, 1, '4,3'))
    for (x, y, lab, dx, dy) in ((t0 + 40, y0 + slope1 * 40, 'a', 12, 0), (tb, yb, 'b', 6, 16), (tc, yc, 'c', 4, -8), (td, yd, 'd', -14, -6)):
        b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3"/>' + T(x + dx, y + dy, lab, 'middle', 12))
    b.append(T(ox + 360, oy + 16, '時間', 'end', 11) + T(ox + 4, 12, '温度', 'start', 11))
    return fig(svg(W, H, ''.join(b)))

DIGITS = '''<div class="opts-grid c5">
<div>①　1</div><div>②　2</div><div>③　3</div><div>④　4</div><div>⑤　5</div>
<div>⑥　6</div><div>⑦　7</div><div>⑧　8</div><div>⑨　9</div><div>⓪　0</div>
</div>'''

def macros(s):
    s = s.replace('{{DIGITS}}', DIGITS)
    return re.sub(r'\[\[(.+?)\|(.+?)\]\]', r'<span class="fr"><span>\1</span><span>\2</span></span>', s)



def fig_cscl():
    b = []
    s, dx, dy = 120, 50, -40
    ox, oy = 70, 190
    F = [(ox, oy), (ox + s, oy), (ox + s, oy - s), (ox, oy - s)]
    B = [(x + dx, y + dy) for x, y in F]
    for i in range(4):
        b.append(L(*F[i], *F[(i + 1) % 4], 1.2))
        b.append(L(*B[i], *B[(i + 1) % 4], 1.2, '4,3' if i in (0, 3) else None))
        b.append(L(*F[i], *B[i], 1.2, '4,3' if i == 0 else None))
    cx, cy = ox + s / 2 + dx / 2, oy - s / 2 + dy / 2
    b.append(f'<circle cx="{cx}" cy="{cy}" r="13" fill="#333" stroke="#000"/>')
    for x, y in F + B:
        b.append(f'<circle cx="{x}" cy="{y}" r="10" fill="#fff" stroke="#000" stroke-width="1.3"/>')
    b.append('<circle cx="290" cy="80" r="9" fill="#fff" stroke="#000" stroke-width="1.3"/>' + T(306, 85, 'Cl⁻', 'start', 12))
    b.append('<circle cx="290" cy="115" r="9" fill="#333" stroke="#000"/>' + T(306, 120, 'Cs⁺', 'start', 12))
    return fig(svg(370, 215, ''.join(b)))


def fig_vapor():
    W, H = 440, 290; ox, oy = 60, 250; pw, ph = 330, 220
    sx, sy = pw / 110, ph / 12
    P = lambda t, p: (ox + t * sx, oy - p * sy)
    b = []
    for p in range(0, 13):
        y = oy - p * sy
        b.append(L(ox, y, ox + pw, y, 0.4 if p % 2 else 0.6).replace('#000', '#999'))
        if p % 2 == 0:
            b.append(T(ox - 5, y + 4, str(p), 'end', 10))
    for t in range(0, 111, 10):
        x = ox + t * sx
        b.append(L(x, oy, x, oy - ph, 0.4).replace('#000', '#999') + T(x, oy + 14, str(t), fs=10))
    b.append(f'<rect x="{ox}" y="{oy - ph}" width="{pw}" height="{ph}" fill="none" stroke="#000"/>')
    data = {
        'A': [(0, 2.46), (10, 3.9), (20, 5.87), (30, 8.6), (34.6, 10.1), (40, 12.0)],
        'B': [(0, 0.16), (20, 0.59), (40, 1.8), (60, 4.7), (70, 7.2), (78, 10.1), (81.5, 12.0)],
        'C': [(0, 0.06), (20, 0.23), (40, 0.74), (60, 1.99), (80, 4.74), (90, 7.01), (100, 10.13), (104.6, 12.0)],
    }
    import numpy as _np
    for k, pts in data.items():
        ts = [p[0] for p in pts]; ps = [p[1] for p in pts]
        tt = _np.linspace(ts[0], ts[-1], 120)
        lp = _np.interp(tt, ts, _np.log(ps))
        b.append(poly([P(t, math.exp(v)) for t, v in zip(tt, lp)], 1.7))
        lt, lpv = ts[-1], 12.0
        b.append(T(P(lt, lpv)[0] - 8, P(lt, lpv)[1] + 14, k, 'end', 12))
    b.append(T(ox + pw, oy + 30, '温度〔℃〕', 'end', 11) + T(ox - 5, oy - ph - 8, '蒸気圧〔×10⁴ Pa〕', 'start', 11))
    return fig(svg(W, H + 20, ''.join(b)))


tpl = (HERE / 'exam.tpl.html').read_text()
for k, f in {'CSCL': fig_cscl, 'VAPOR': fig_vapor}.items():
    tpl = tpl.replace('{{FIG_' + k + '}}', f())
(HERE / 'exam.html').write_text(macros(tpl))
p = HERE / 'answer.tpl.html'
if p.exists():
    (HERE / 'answer.html').write_text(macros(p.read_text()))
print('ok')
