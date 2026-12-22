import re, pathlib
HERE = pathlib.Path(__file__).parent


def ellipse_fig():
    cx, cy, a, b = 230, 105, 160, 85
    c = (a * a - b * b) ** 0.5
    fx = cx - c
    t = lambda x, y, s, anchor='middle': f'<text x="{x}" y="{y}" text-anchor="{anchor}">{s}</text>'
    dot = lambda x, y, r: f'<circle cx="{x}" cy="{y}" r="{r}" fill="#000"/>'
    body = (f'<ellipse cx="{cx}" cy="{cy}" rx="{a}" ry="{b}" fill="none" stroke="#000" stroke-width="1.5"/>'
            f'<line x1="{cx - a}" y1="{cy}" x2="{cx + a}" y2="{cy}" stroke="#000" stroke-dasharray="4,3"/>'
            + dot(fx, cy, 8) + t(fx, cy + 24, '太陽') + dot(cx - a, cy, 4) + dot(cx + a, cy, 4)
            + t(cx - a - 8, cy + 4, '近日点 P', 'end') + t(cx + a + 8, cy + 4, '遠日点 Q', 'start'))
    return ('<div class="fig"><svg width="380" height="166" viewBox="0 0 480 210" font-family="IPAPMincho" font-size="12">'
            + body + '</svg></div>')


for name in ('exam', 'answer'):
    s = (HERE / f'{name}.tpl.html').read_text().replace('{{FIG}}', ellipse_fig())
    s = re.sub(r'\[\[(.+?)\|(.+?)\]\]', r'<span class="fr"><span>\1</span><span>\2</span></span>', s)
    (HERE / f'{name}.html').write_text(s)
