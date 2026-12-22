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



def circ(x, y, r=3, fill='#000'):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="#000"/>'


def fig_table():
    b = []
    b.append('<rect x="30" y="80" width="260" height="10" fill="#ddd" stroke="#000"/>' + L(45, 90, 45, 205, 3) + L(270, 90, 270, 205, 3))
    b.append(L(10, 205, 400, 205, 1.3))
    b.append('<rect x="90" y="50" width="56" height="30" fill="#fff" stroke="#000" stroke-width="1.5"/>' + T(118, 70, 'A', fs=13))
    b.append(T(118, 42, '質量 <tspan font-style="italic">M</tspan>', fs=12))
    b.append(L(146, 65, 300, 65, 1.3) + circ(300, 79, 14, '#fff') + circ(300, 79, 2) + L(290, 85, 300, 79, 2))
    b.append(L(314, 79, 314, 130, 1.3))
    b.append('<rect x="297" y="130" width="34" height="30" fill="#fff" stroke="#000" stroke-width="1.5"/>' + T(314, 150, 'B', fs=13))
    b.append(T(340, 150, '質量 <tspan font-style="italic">m</tspan>', 'start', 12))
    b.append(L(365, 160, 365, 205, 0.9, arrow=True) + L(365, 205, 365, 160, 0.9, arrow=True) + L(332, 160, 378, 160, 0.6, '3,3') + T(374, 188, 'h', 'start', 13, True))
    b.append(T(60, 222, '床', 'start', 11))
    return fig(svg(420, 228, ''.join(b)))


def mini_graph(label, pts, xl, yl, w=150, h=110, extra=''):
    ox, oy = 24, h - 20
    pw, ph = w - ox - 18, h - 42
    b = [L(ox, oy, ox + pw + 10, oy, 1, arrow=True), L(ox, oy, ox, oy - ph - 14, 1, arrow=True)]
    for seg in pts:
        b.append(poly([(ox + x * pw, oy - y * ph) for x, y in seg], 1.8))
    b.append(T(ox + pw + 12, oy + 13, xl, 'end', 11, True) + T(ox - 3, 16, yl, 'end', 11, True) + T(ox - 4, oy + 11, 'O', 'end', 10))
    return f'<div><div style="font-family:IPAPMincho">{label}</div>{svg(w, h, "".join(b) + extra, 11)}</div>'


def fig_vt():
    def mark(t):
        x = 24 + t * 108
        return L(x, 90, x, 94, 1) + T(x, 105, '<tspan font-style="italic">t</tspan><tspan font-size="7" dy="2">1</tspan>', fs=10)
    g = [('①', [[(0, 0), (.4, .85), (.95, .85)]]),
         ('②', [[(0, 0), (.4, .85)], [(.4, 0), (.95, 0)]]),
         ('③', [[(0, 0), (.4, .85), (.75, 0), (.95, 0)]]),
         ('④', [[(0, 0), (.4, .85), (.95, .3)]])]
    g[3] = ('④', [[(0, 0), (.4, .85)], [(.4 + i * .055, .85 - .85 * (i / 10) ** 2) for i in range(11)]])
    return '<div class="graphs g4">' + ''.join(mini_graph(l, p, 't', 'v', extra=mark(.4)) for l, p in g) + '</div>'


def fig_water():
    b = []
    s1, s2, p = (100, 150), (280, 150), (290, 40)
    for c in (s1, s2):
        for r in (20, 40, 60):
            b.append(f'<circle cx="{c[0]}" cy="{c[1]}" r="{r}" fill="none" stroke="#999" stroke-width="0.8"/>')
        b.append(circ(*c, 4))
    b.append(L(*s1, *p, 1, '4,3') + L(*s2, *p, 1, '4,3') + circ(*p, 3.5))
    b.append(T(88, 178, 'S<tspan font-size="9" dy="3">1</tspan>', fs=13) + T(292, 178, 'S<tspan font-size="9" dy="3">2</tspan>', fs=13))
    b.append(T(300, 36, 'P', 'start', 13))
    b.append(L(*s1, *s2, 0.8) + T(190, 165, '6.0 cm', fs=11))
    b.append(T(172, 88, '10.0 cm', 'end', 11) + T(298, 100, '7.0 cm', 'start', 11))
    return fig(svg(400, 215, ''.join(b)))


def fig_flux():
    ox, oy, pw, ph = 70, 130, 300, 90
    X = lambda t: ox + t / 0.6 * pw
    Y = lambda v: oy - v / 2.0 * ph
    b = [L(ox, oy, ox + pw + 15, oy, 1, arrow=True), L(ox, oy, ox, oy - ph - 22, 1, arrow=True)]
    b.append(poly([(X(0), Y(0)), (X(.2), Y(2)), (X(.4), Y(2)), (X(.5), Y(0))], 1.8))
    b.append(L(ox, Y(2), X(.2), Y(2), 0.6, '3,3') + T(ox - 6, Y(2) + 4, '2.0', 'end', 11) + T(ox - 5, oy + 12, 'O', 'end', 11))
    for t in (0.2, 0.4, 0.5):
        if t < 0.5:
            b.append(L(X(t), Y(2), X(t), oy, 0.6, '3,3'))
        b.append(T(X(t), oy + 15, f'{t:.1f}', fs=11))
    b.append(T(ox + pw + 20, oy + 28, '時間〔s〕', 'end', 11) + T(ox - 40, oy - ph - 28, '磁束〔×10⁻³ Wb〕', 'start', 11))
    return fig(svg(430, 165, ''.join(b)))


def fig_emf():
    g = [('①', [[(0, 0), (.33, .5), (.67, .5), (.83, 0)]]),
         ('②', [[(0, .42), (.33, .42)], [(.33, 0), (.67, 0)], [(.67, .42), (.83, .42)]]),
         ('③', [[(0, .84), (.33, .84)], [(.33, 0), (.67, 0)], [(.67, .42), (.83, .42)]]),
         ('④', [[(0, .42), (.33, .42)], [(.33, 0), (.67, 0)], [(.67, .84), (.83, .84)]])]
    def marks():
        o = []
        for t, l in ((.33, '0.2'), (.67, '0.4'), (.83, '0.5')):
            x = 24 + t * 108
            o.append(L(x, 88, x, 92, 1) + T(x, 104, l, fs=9))
        return ''.join(o)
    return '<div class="graphs g4">' + ''.join(mini_graph(l, p, 't', '|V|', extra=marks()) for l, p in g) + '</div>'


def fig_pvr():
    ox, oy = 70, 170
    x1, x2, y1, y2 = 140, 230, 125, 60
    b = [L(ox, oy, 280, oy, 1, arrow=True), L(ox, oy, ox, 20, 1, arrow=True)]
    b.append(L(x1, y1, x1, y2, 1.8) + L(x1, y2, x2, y2, 1.8) + L(x2, y2, x2, y1, 1.8) + L(x2, y1, x1, y1, 1.8))
    b.append(L(x1, y1, x1, 92, 1.6, arrow=True) + L(x1, y2, 195, y2, 1.6, arrow=True) + L(x2, y2, x2, 98, 1.6, arrow=True) + L(x2, y1, 175, y1, 1.6, arrow=True))
    for x, y, n, a, dx, dy in ((x1, y1, 'A', 'end', -5, 14), (x1, y2, 'B', 'end', -5, -5), (x2, y2, 'C', 'start', 5, -5), (x2, y1, 'D', 'start', 5, 14)):
        b.append(circ(x, y) + T(x + dx, y + dy, n, a, 13))
    for y, l in ((y1, '<tspan font-style="italic">p</tspan><tspan font-size="9" dy="3">0</tspan>'), (y2, '2<tspan font-style="italic">p</tspan><tspan font-size="9" dy="3">0</tspan>')):
        b.append(L(ox, y, x1, y, 0.6, '3,3') + T(ox - 6, y + 4, l, 'end', 12))
    for x, l in ((x1, '<tspan font-style="italic">V</tspan><tspan font-size="9" dy="3">0</tspan>'), (x2, '2<tspan font-style="italic">V</tspan><tspan font-size="9" dy="3">0</tspan>')):
        b.append(L(x, y1, x, oy, 0.6, '3,3') + T(x, oy + 16, l, fs=12))
    b.append(T(284, oy + 14, 'V', 'end', 13, True) + T(ox - 8, 26, 'p', 'end', 13, True) + T(ox - 4, oy + 14, 'O', 'end', 11))
    return fig(svg(320, 195, ''.join(b)))


DIGITS = '''<div class="opts-grid c5">
<div>①　1</div><div>②　2</div><div>③　3</div><div>④　4</div><div>⑤　5</div>
<div>⑥　6</div><div>⑦　7</div><div>⑧　8</div><div>⑨　9</div><div>⓪　0</div>
</div>'''


def macros(s):
    s = s.replace('{{DIGITS}}', DIGITS)
    return re.sub(r'\[\[(.+?)\|(.+?)\]\]', r'<span class="fr"><span>\1</span><span>\2</span></span>', s)



tpl = (HERE / 'exam.tpl.html').read_text()
for k, f in {'TABLE': fig_table, 'VT': fig_vt, 'WATER': fig_water, 'FLUX': fig_flux, 'EMF': fig_emf, 'PV': fig_pvr}.items():
    tpl = tpl.replace('{{FIG_' + k + '}}', f())
(HERE / 'exam.html').write_text(macros(tpl))
p = HERE / 'answer.tpl.html'
if p.exists():
    (HERE / 'answer.html').write_text(macros(p.read_text()))
print('ok')
