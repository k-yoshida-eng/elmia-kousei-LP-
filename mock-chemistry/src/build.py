import math, pathlib

HERE = pathlib.Path(__file__).parent
FONT = 'font-family="IPAMincho, serif"'


def fig_co2():
    W, H = 420, 300
    ox, oy = 50, 260  # origin
    s = [f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" {FONT} font-size="12">']
    s.append('<defs><marker id="ar" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z"/></marker></defs>')
    s.append(f'<line x1="{ox}" y1="{oy}" x2="{W-20}" y2="{oy}" stroke="#000" marker-end="url(#ar)"/>')
    s.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="15" stroke="#000" marker-end="url(#ar)"/>')
    s.append(f'<text x="{W-20}" y="{oy+28}" text-anchor="end">温度〔℃〕</text>')
    s.append(f'<text x="{ox-8}" y="12" text-anchor="end">圧力〔Pa〕</text>')
    T = (170, 190)   # triple point
    C = (310, 75)    # critical point
    # sublimation curve
    s.append(f'<path d="M70,250 Q130,236 {T[0]},{T[1]}" fill="none" stroke="#000" stroke-width="1.6"/>')
    # melting curve
    s.append(f'<path d="M{T[0]},{T[1]} L196,30" fill="none" stroke="#000" stroke-width="1.6"/>')
    # vaporization curve
    s.append(f'<path d="M{T[0]},{T[1]} Q250,160 {C[0]},{C[1]}" fill="none" stroke="#000" stroke-width="1.6"/>')
    for p in (T, C):
        s.append(f'<circle cx="{p[0]}" cy="{p[1]}" r="3.2"/>')
    # guides
    s.append(f'<line x1="{ox}" y1="{T[1]}" x2="{T[0]}" y2="{T[1]}" stroke="#000" stroke-dasharray="3,3"/>')
    s.append(f'<line x1="{T[0]}" y1="{T[1]}" x2="{T[0]}" y2="{oy}" stroke="#000" stroke-dasharray="3,3"/>')
    s.append(f'<line x1="{ox}" y1="{C[1]}" x2="{C[0]}" y2="{C[1]}" stroke="#000" stroke-dasharray="3,3"/>')
    s.append(f'<line x1="{C[0]}" y1="{C[1]}" x2="{C[0]}" y2="{oy}" stroke="#000" stroke-dasharray="3,3"/>')
    s.append(f'<line x1="{ox}" y1="240" x2="{W-40}" y2="240" stroke="#000" stroke-dasharray="1,3"/>')
    s.append(f'<text x="{ox-4}" y="{T[1]+4}" text-anchor="end" font-size="10.5">5.2×10⁵</text>')
    s.append(f'<text x="{ox-4}" y="{C[1]+4}" text-anchor="end" font-size="10.5">7.4×10⁶</text>')
    s.append(f'<text x="{ox-4}" y="244" text-anchor="end" font-size="10.5">1.0×10⁵</text>')
    s.append(f'<text x="{T[0]}" y="{oy+15}" text-anchor="middle" font-size="10.5">−57</text>')
    s.append(f'<text x="{C[0]}" y="{oy+15}" text-anchor="middle" font-size="10.5">31</text>')
    s.append(f'<text x="{T[0]+8}" y="{T[1]+16}" font-size="11">三重点</text>')
    s.append(f'<text x="{C[0]+6}" y="{C[1]-6}" font-size="11">臨界点</text>')
    s.append('<text x="110" y="120" font-size="13">固体</text>')
    s.append('<text x="230" y="110" font-size="13">液体</text>')
    s.append('<text x="300" y="200" font-size="13">気体</text>')
    s.append('</svg>')
    return '<div class="fig">' + ''.join(s) + '</div>'


def fig_sep():
    W, H = 520, 275
    s = [f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" {FONT} font-size="11.5">']

    def box(x, y, w, h, t):
        s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000"/>')
        lines = t.split('|')
        for i, ln_ in enumerate(lines):
            yy = y + h / 2 + (i - (len(lines) - 1) / 2) * 14 + 4
            s.append(f'<text x="{x + w / 2}" y="{yy}" text-anchor="middle">{ln_}</text>')

    def ln(x1, y1, x2, y2):
        s.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#000"/>')

    def split(cx, y0, xl, xr, y1, label):
        ln(cx, y0, cx, y1 - 14); ln(xl, y1 - 14, xr, y1 - 14); ln(xl, y1 - 14, xl, y1); ln(xr, y1 - 14, xr, y1)
        s.append(f'<text x="{cx + 8}" y="{(y0 + y1 - 14) / 2 + 4}">{label}</text>')

    box(30, 6, 160, 36, '混合物のジエチル|エーテル溶液')
    split(110, 42, 60, 160, 82, '希塩酸を加えてよく振り混ぜる')
    box(30, 82, 60, 26, '水層Ⅰ'); box(120, 82, 80, 26, 'エーテル層')
    split(160, 108, 110, 210, 162, '炭酸水素ナトリウム水溶液を加えてよく振り混ぜる')
    box(80, 162, 60, 26, '水層Ⅱ'); box(170, 162, 80, 26, 'エーテル層')
    split(210, 188, 160, 260, 242, '水酸化ナトリウム水溶液を加えてよく振り混ぜる')
    box(130, 242, 60, 26, '水層Ⅲ'); box(220, 242, 80, 26, 'エーテル層')
    s.append('</svg>')
    return '<div class="fig">' + ''.join(s) + '</div>'


def curve(V, k, t0, t1, sx, sy, ox, oy, n=80):
    pts = []
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        v = V * (1 - math.exp(-k * t))
        pts.append(f'{ox + t * sx:.1f},{oy - v * sy:.1f}')
    return 'M' + ' L'.join(pts)


def o2_panel(W, H, curves, label=None, ticks=True, fs=11):
    ox, oy = 46, H - 30
    tmax, vmax = 16, 120
    sx = (W - ox - 14) / tmax
    sy = (oy - 14) / vmax
    s = [f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" {FONT} font-size="{fs}">']
    # grid
    for v in range(0, vmax + 1, 20):
        y = oy - v * sy
        s.append(f'<line x1="{ox}" y1="{y:.1f}" x2="{ox + tmax * sx:.1f}" y2="{y:.1f}" stroke="#bbb" stroke-width="0.6"/>')
        if ticks:
            s.append(f'<text x="{ox - 4}" y="{y + 4:.1f}" text-anchor="end">{v}</text>')
    for t in range(0, tmax + 1, 4):
        x = ox + t * sx
        s.append(f'<line x1="{x:.1f}" y1="{oy}" x2="{x:.1f}" y2="{oy - vmax * sy:.1f}" stroke="#bbb" stroke-width="0.6"/>')
        if ticks:
            s.append(f'<text x="{x:.1f}" y="{oy + 14}" text-anchor="middle">{t}</text>')
    s.append(f'<rect x="{ox}" y="{oy - vmax * sy:.1f}" width="{tmax * sx:.1f}" height="{vmax * sy:.1f}" fill="none" stroke="#000"/>')
    for V, k, dash, wdt in curves:
        d = curve(V, k, 0, tmax, sx, sy, ox, oy)
        extra = ' stroke-dasharray="5,3"' if dash else ''
        s.append(f'<path d="{d}" fill="none" stroke="#000" stroke-width="{wdt}"{extra}/>')
    s.append(f'<text x="{ox + tmax * sx / 2:.1f}" y="{H - 2}" text-anchor="middle">反応時間〔min〕</text>')
    s.append(f'<text x="12" y="{oy - vmax * sy / 2:.1f}" text-anchor="middle" transform="rotate(-90 12 {oy - vmax * sy / 2:.1f})">O₂の体積〔mL〕</text>')
    s.append('</svg>')
    svg = ''.join(s)
    if label:
        return f'<div style="text-align:center"><div style="text-align:left;font-family:IPAMincho">{label}</div>{svg}</div>'
    return svg


V2, K = 98.6, 0.25


def fig_o2_i():
    return '<div class="fig">' + o2_panel(330, 210, [(V2, K, False, 1.8)]) + '</div>'


def fig_o2_opts():
    opts = [
        ('①', (V2 / 2, K * 2)),
        ('②', (V2 / 2, K)),
        ('③', (V2, K / 2)),
        ('④', (V2 / 2, K / 2)),
    ]
    cells = []
    for lab, (V, k) in opts:
        cells.append(o2_panel(300, 190, [(V2, K, True, 1.0), (V, k, False, 1.8)], label=lab, fs=10))
    return ('<div style="display:grid;grid-template-columns:1fr 1fr;gap:2mm 4mm;margin:2mm 0 0 1.2em">'
            + ''.join(cells) + '</div>')


tpl = (HERE / 'exam.tpl.html').read_text()
tpl = (tpl.replace('{{FIG_CO2}}', fig_co2())
          .replace('{{FIG_SEP}}', fig_sep())
          .replace('{{FIG_O2_I}}', fig_o2_i())
          .replace('{{FIG_O2_OPTS}}', fig_o2_opts()))
(HERE / 'exam.html').write_text(tpl)
print('exam.html written')
