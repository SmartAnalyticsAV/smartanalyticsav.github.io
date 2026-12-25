"""SVG-графики для страниц проектов: цвета через CSS-переменные, подсказки через <title>."""
import html
E = lambda s: html.escape(str(s), quote=True)
W, H = 600, 300
L, R, T, B = 56, 16, 18, 40

def fmt(v, unit=''):
    s = f'{v:,.1f}'.replace(',', ' ').replace('.', ',')
    s = s[:-2] if s.endswith(',0') else s
    return s + unit

def _frame(ymax, ymin=0, ticks=4, unit=''):
    out = []
    for i in range(ticks + 1):
        v = ymin + (ymax - ymin) * i / ticks
        y = T + (H - T - B) * (1 - (v - ymin) / (ymax - ymin))
        out.append(f'<line class="gr" x1="{L}" x2="{W-R}" y1="{y:.1f}" y2="{y:.1f}"/><text class="tk" x="{L-8}" y="{y+4:.1f}" text-anchor="end">{fmt(v)}</text>')
    return ''.join(out)

def _y(v, ymax, ymin=0):
    return T + (H - T - B) * (1 - (v - ymin) / (ymax - ymin))

def bars(labels, values, ymax, unit='', every=1, hl=(), cls='s1', hlcls='s2', label_last=True):
    n = len(values); slot = (W - L - R) / n; bw = max(4, slot - 6)
    out = [_frame(ymax, unit=unit)]
    for i, (lab, v) in enumerate(zip(labels, values)):
        x = L + i * slot + (slot - bw) / 2; y = _y(v, ymax); h = _y(0, ymax) - y
        c = hlcls if i in hl else cls
        out.append(f'<rect class="m {c}" x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{max(h,0):.1f}" rx="3"><title>{E(lab)}: {fmt(v, unit)}</title></rect>')
        if i % every == 0:
            out.append(f'<text class="tk" x="{x+bw/2:.1f}" y="{H-B+18}" text-anchor="middle">{E(lab)}</text>')
    if label_last:
        out.append(f'<text class="vl" x="{x+bw/2:.1f}" y="{y-6:.1f}" text-anchor="middle">{fmt(values[-1], unit)}</text>'
                   f'<text class="vl" x="{L+(slot-bw)/2+bw/2:.1f}" y="{_y(values[0],ymax)-6:.1f}" text-anchor="middle">{fmt(values[0], unit)}</text>')
    return svg(''.join(out))

def lines(labels, series, ymax, unit='', every=1, area=True):
    n = len(labels); step = (W - L - R) / (n - 1)
    out = [_frame(ymax, unit=unit)]
    for i, lab in enumerate(labels):
        if i % every == 0:
            out.append(f'<text class="tk" x="{L+i*step:.1f}" y="{H-B+18}" text-anchor="middle">{E(lab)}</text>')
    for name, vals, cls in series:
        pts = [(L + i * step, _y(v, ymax)) for i, v in enumerate(vals)]
        d = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
        if area:
            out.append(f'<path class="ar {cls}" d="{d} L{pts[-1][0]:.1f} {_y(0,ymax):.1f} L{pts[0][0]:.1f} {_y(0,ymax):.1f}Z"/>')
        out.append(f'<path class="ln {cls}" d="{d}"/>')
        for (x, y), v, lab in zip(pts, vals, labels):
            out.append(f'<circle class="pt {cls}" cx="{x:.1f}" cy="{y:.1f}" r="9"><title>{E(name)}, {E(lab)}: {fmt(v, unit)}</title></circle>')
        x, y = pts[-1]; out.append(f'<text class="vl" x="{x-4:.1f}" y="{y-10:.1f}" text-anchor="end">{fmt(vals[-1], unit)}</text>')
        x, y = pts[0]; out.append(f'<text class="vl" x="{x+4:.1f}" y="{y-10:.1f}">{fmt(vals[0], unit)}</text>')
    return svg(''.join(out))

def waterfall(items, ymax, unit=''):
    """items: (label, value, kind) kind: 'total' | 'delta'"""
    n = len(items); slot = (W - L - R) / n; bw = slot - 14
    out = [_frame(ymax, unit=unit)]; run = 0
    for i, (lab, v, kind) in enumerate(items):
        x = L + i * slot + 7
        if kind == 'total':
            top, bot, cls = v, 0, 's1'; run = v
        else:
            top, bot = (run, run + v) if v < 0 else (run + v, run); run += v; cls = 's2' if v < 0 else 's1'
        y1, y2 = _y(max(top, bot), ymax), _y(min(top, bot), ymax)
        out.append(f'<rect class="m {cls}" x="{x:.1f}" y="{y1:.1f}" width="{bw:.1f}" height="{max(y2-y1,1):.1f}" rx="3"><title>{E(lab)}: {fmt(v, unit)}</title></rect>')
        out.append(f'<text class="vl" x="{x+bw/2:.1f}" y="{y1-6:.1f}" text-anchor="middle">{fmt(v, unit)}</text>')
        out.append(f'<text class="tk" x="{x+bw/2:.1f}" y="{H-B+18}" text-anchor="middle">{E(lab)}</text>')
    return svg(''.join(out))

def hbars(items, xmax, unit='', h=None):
    """items: (label, value, cls, shown_text_or_None)"""
    rowh = 52; hh = h or (len(items) * rowh + 20); lab_w = 210
    out = []
    zero = lab_w + (W - lab_w - 90) * (0 - min(0, min(v for _, v, _, _ in items))) / (xmax - min(0, min(v for _, v, _, _ in items)))
    span = W - lab_w - 90; vmin = min(0, min(v for _, v, _, _ in items))
    for i, (lab, v, cls, txt) in enumerate(items):
        y = 14 + i * rowh
        x0 = lab_w + span * (min(v, 0) - vmin) / (xmax - vmin); x1 = lab_w + span * (max(v, 0) - vmin) / (xmax - vmin)
        out.append(f'<text class="hl" x="{lab_w-12}" y="{y+22}" text-anchor="end">{E(lab)}</text>')
        out.append(f'<rect class="m {cls}" x="{x0:.1f}" y="{y+6}" width="{max(x1-x0,4):.1f}" height="24" rx="4"><title>{E(lab)}: {E(txt or fmt(v, unit))}</title></rect>')
        out.append(f'<text class="vl" x="{max(x1,x0+4)+8:.1f}" y="{y+23}">{E(txt or fmt(v, unit))}</text>')
    if vmin < 0:
        out.append(f'<line class="ax" x1="{zero:.1f}" x2="{zero:.1f}" y1="8" y2="{hh-8}"/>')
    return svg(''.join(out), hh)

def svg(body, h=H):
    return f'<svg class="viz" viewBox="0 0 {W} {h}" role="img">{body}</svg>'
