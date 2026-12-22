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



def fig_heat():
    ox, oy, pw, ph = 60, 210, 350, 160
    X = lambda t: ox + t / 10 * pw
    Y = lambda v: oy - 30 - v / 120 * ph
    b = [L(ox, oy, ox + pw + 20, oy, 1, arrow=True), L(ox, oy, ox, oy - ph - 30, 1, arrow=True)]
    b.append(poly([(X(0), Y(0)), (X(3.0), Y(0)), (X(6.8), Y(100)), (X(10), Y(100))], 1.8))
    for v, l in ((0, '0'), (100, '100')):
        b.append(L(ox - 3, Y(v), ox + 3, Y(v)) + T(ox - 7, Y(v) + 4, l, 'end', 11))
    b.append(L(ox, Y(100), X(6.8), Y(100), 0.6, '3,3'))
    for t, l in ((3.0, '3.0'), (6.8, '6.8')):
        yv = Y(0) if t < 5 else Y(100)
        b.append(L(X(t), yv, X(t), oy, 0.6, '3,3') + T(X(t), oy + 15, l, fs=11))
    b.append(T(ox + pw + 20, oy + 28, '加熱時間〔分〕', 'end', 11) + T(ox - 5, oy - ph - 26, '温度〔℃〕', 'end', 11))
    return fig(svg(460, 245, ''.join(b)))


def fig_sep():
    def box(x, y, w, t, h=26):
        return f'<rect x="{x - w / 2}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000"/>' + T(x, y + 17, t, fs=12)
    b = [box(170, 5, 250, 'Pb²⁺，Cu²⁺，Zn²⁺，Ca²⁺ を含む水溶液')]
    steps = [(31, '希塩酸を加える', '沈殿 A'), (100, '硫化水素を通じる', '沈殿 B'),
             (169, 'アンモニア水を加えて塩基性にし，硫化水素を通じる', '沈殿 C'),
             (238, '炭酸アンモニウム水溶液を加える', '沈殿 D')]
    for i, (y, op, pre) in enumerate(steps):
        b.append(L(170, y, 170, y + 42, 1.2, arrow=True))
        b.append(T(178, y + 16, op, 'start', 10))
        b.append(L(170, y + 27, 410, y + 27, 1.2, arrow=True) + box(445, y + 14, 66, pre))
        if i < 3:
            b.append(box(170, y + 43, 60, 'ろ液'))
    b.append(box(170, 281, 60, 'ろ液'))
    return fig(svg(490, 312, ''.join(b)))


tpl = (HERE / 'exam.tpl.html').read_text()
for k, f in {'HEAT': fig_heat, 'SEP': fig_sep}.items():
    tpl = tpl.replace('{{FIG_' + k + '}}', f())
(HERE / 'exam.html').write_text(macros(tpl))

a = (HERE / 'answer.tpl.html').read_text()
(HERE / 'answer.html').write_text(macros(a))
print('ok')
