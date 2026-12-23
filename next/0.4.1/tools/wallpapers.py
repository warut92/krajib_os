#!/usr/bin/env python3
"""สร้างวอลเปเปอร์นกกระจิบ 20 แบบ (SVG) : wallpapers.py โฟลเดอร์SVG [โฟลเดอร์PNG] [เลขนำหน้า เช่น 11,12]"""
import math, os, random, re, sys
import cairo, gi
gi.require_version('Rsvg', '2.0'); gi.require_version('Pango', '1.0'); gi.require_version('PangoCairo', '1.0')
from gi.repository import Pango, PangoCairo, Rsvg

W, H = 1920, 1080
BASE = dict(t1='#5d7a3a', t2='#7c9a4b', leg='#b9773f', belly='#f4efdf', back='#8aa653',
            wing='#5d7a3a', cap='#c8602d', beak='#4a3b32', eye='#22262a')
r1 = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')


# ---------- ตัวนก ----------
def place(body, x, y, s=1, flip=False, rot=0, ox=180, oy=226):
    """วางให้จุด (ox,oy) ในภาพย่อย ไปอยู่ที่ (x,y)"""
    return (f'<g transform="translate({r1(x)} {r1(y)}) rotate({rot}) scale({-s if flip else s} {s}) '
            f'translate({-ox} {-oy})" stroke-linecap="round" stroke-linejoin="round">{body}</g>')

def bird(c=None, sleep=False, legs=True):
    c = {**BASE, **(c or {})}
    eye = (f'<path d="M226 84 q10 9 20 0" stroke="{c["eye"]}" stroke-width="5" fill="none"/>' if sleep else
           f'<circle cx="236" cy="84" r="8" fill="{c["eye"]}"/><circle cx="239" cy="81" r="2.6" fill="#fff"/>')
    bk = f'<path d="{"M244 104 L262 99 L259 134 Z" if sleep else "M260 80 L312 88 L261 97 Z"}" fill="{c["beak"]}"/>'
    leg = (f'<path d="M168 186 l-8 34 m-12 4 l12 -4 l14 5 M200 188 l2 33 m-13 4 l13 -4 l13 5" '
           f'stroke="{c["leg"]}" stroke-width="6" fill="none"/>') if legs else ''
    return f'''<path d="M118 118 L40 28 L58 22 L146 96 Z" fill="{c['t1']}"/><path d="M58 22 L74 20 L156 92 L140 100 Z" fill="{c['t2']}"/>{leg}
<ellipse cx="178" cy="134" rx="72" ry="60" fill="{c['belly']}"/>
<path d="M106 128 C104 74 160 54 206 78 C222 92 214 128 176 146 C146 160 112 160 106 128 Z" fill="{c['back']}"/>
<path d="M112 122 C132 108 172 110 184 126 C168 152 126 156 112 122 Z" fill="{c['wing']}"/>
<circle cx="222" cy="86" r="42" fill="{c['belly']}"/><path d="M181 80 C184 36 246 30 262 74 C240 66 214 82 181 92 Z" fill="{c['cap']}"/>
{bk}{eye}'''

def flying():
    """ท่าบิน หันขวา จุดกลางตัวราว (180,140)"""
    c = BASE
    return f'''<path d="M196 118 C168 60 176 4 226 -46 C262 0 262 66 238 116 Z" fill="{c['t1']}"/>
<path d="M112 138 L6 124 L4 142 L112 162 Z" fill="{c['t2']}"/><path d="M112 152 L4 142 L12 160 L118 172 Z" fill="{c['t1']}"/>
<path d="M92 146 C120 96 210 78 262 104 C286 140 250 196 188 198 C140 198 106 178 92 146 Z" fill="{c['belly']}"/>
<path d="M92 146 C120 92 210 72 256 98 C250 136 200 160 150 160 C124 160 104 156 92 146 Z" fill="{c['back']}"/>
<circle cx="262" cy="110" r="42" fill="{c['belly']}"/><path d="M221 104 C224 60 286 54 302 98 C280 90 254 106 221 116 Z" fill="{c['cap']}"/>
<path d="M300 104 L352 112 L301 121 Z" fill="{c['beak']}"/><circle cx="276" cy="108" r="8" fill="{c['eye']}"/><circle cx="279" cy="105" r="2.6" fill="#fff"/>
<path d="M208 124 C160 112 92 60 84 -34 C140 -24 214 26 226 112 Z" fill="{c['t2']}"/>
<path d="M208 124 C172 104 128 62 112 4 M212 118 C190 92 164 52 150 14" stroke="{c['t1']}" stroke-width="5" fill="none"/>
<path d="M176 196 l-24 14 M192 198 l-22 16" stroke="{c['leg']}" stroke-width="6"/>'''

def chick(openb=True):
    """ลูกนกมองตรง จุดกลาง (0,0)"""
    c = BASE
    beak = ('<path d="M-22 12 L0 -8 L22 12 L0 40 Z" fill="#e9a13b"/><path d="M-13 13 L0 2 L13 13 L0 29 Z" fill="#a8392b"/>' if openb
            else '<path d="M-13 8 L13 8 L0 28 Z" fill="#4a3b32"/>')
    return f'''<circle r="62" fill="{c['belly']}"/><path d="M-60 -14 C-52 -84 52 -84 60 -14 C34 -34 14 -30 0 -14 C-14 -30 -34 -34 -60 -14 Z" fill="{c['cap']}"/>
<path d="M-6 -62 q-8 -20 -20 -22 M2 -62 q2 -18 12 -26" stroke="{c['cap']}" stroke-width="6" fill="none"/>
<circle cx="-29" cy="0" r="8" fill="{c['eye']}"/><circle cx="29" cy="0" r="8" fill="{c['eye']}"/><circle cx="-26" cy="-3" r="2.6" fill="#fff"/><circle cx="32" cy="-3" r="2.6" fill="#fff"/>{beak}'''

def leaf(x, y, rot, s, fill, vein='#fff', vo=.14):
    return (f'<g transform="translate({r1(x)} {r1(y)}) rotate({r1(rot)}) scale({s})"><path d="M0 0 C40 -60 150 -70 230 0 C150 50 50 50 0 0 Z" fill="{fill}"/>'
            f'<path d="M0 0 L215 0" stroke="{vein}" stroke-opacity="{vo}" stroke-width="3"/></g>')

def grad(i, stops, x2=0, y2=1):
    s = ''.join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a[0]}"' if a else '') + '/>' for o, c, *a in stops)
    return f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}">{s}</linearGradient>'

def rgrad(i, stops):
    return f'<radialGradient id="{i}">' + ''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + '</radialGradient>'

def rect(fill, extra=''):
    return f'<rect width="{W}" height="{H}" fill="{fill}" {extra}/>'

def ridge(fill, base, amps, step=40, op=1):
    """แนวเขา/คลื่นเต็มความกว้าง"""
    pts = [(x, base + sum(a * math.sin(x / w + p) for a, w, p in amps)) for x in range(-step, W + step * 2, step)]
    return f'<path d="M{-step} {H} L' + ' '.join(f'{x} {r1(y)}' for x, y in pts) + f' L{W+step*2} {H} Z" fill="{fill}" opacity="{op}"/>'

def text(s, font, size):
    """ตัวหนังสือ -> เส้นรูปทรง จึงไม่ต้องมีฟอนต์ในเครื่องที่เปิด  คืน (path, x, y, w, h, baseline) ของหมึกจริง"""
    cr = cairo.Context(cairo.RecordingSurface(cairo.CONTENT_ALPHA, None))
    lay = PangoCairo.create_layout(cr); fd = Pango.FontDescription(font); fd.set_absolute_size(size * Pango.SCALE)
    lay.set_font_description(fd); lay.set_text(s, -1); PangoCairo.layout_path(cr, lay)
    x0, y0, x1, y1 = cr.path_extents()
    d = ''.join('MLCZ'[t] + ' '.join(r1(v) for v in p) for t, p in cr.copy_path())
    return d, x0, y0, x1 - x0, y1 - y0, lay.get_baseline() / Pango.SCALE


# ---------- 10 แบบ ----------
def w01_name():
    d1, x1, y1, w1, h1, b1 = text('กระจิบ', 'Noto Looped Thai Bold', 285)
    d2, x2, y2, w2, h2, b2 = text('OS', 'Noto Sans Bold', 285)
    gap, base = 62, 740
    left = (W - (w1 + gap + w2)) / 2 + 40
    ox = left + w1 + gap
    o = grad('g', [(0, '#24584f'), (1, '#0f2a2c')], 1, 1)
    b = rect('url(#g)') + f'<circle cx="{r1(ox+w2/2)}" cy="500" r="430" fill="#fff" opacity=".045"/><circle cx="{r1(ox+w2/2)}" cy="500" r="310" fill="#fff" opacity=".045"/>'
    b += f'<path transform="translate({r1(left-x1)} {r1(base-b1)})" d="{d1}" fill="#f4efdf"/>'
    b += f'<path transform="translate({r1(ox-x2)} {r1(base-b2)})" d="{d2}" fill="#e27a3f"/>'
    top = base - b2 + y2
    b += place(bird(dict(beak='#e9b949')), ox + w2 * .30, top + 6, 1.15)
    y = base + 95
    b += f'<path d="M{r1(left)} {y} C{r1(left+400)} {y-34} {r1(ox-200)} {y+34} {r1(ox+w2)} {y-6}" stroke="#8aa653" stroke-width="9" fill="none" stroke-linecap="round"/>'
    for t, up in ((.12, 1), (.2, 0), (.42, 1), (.5, 0), (.74, 1), (.82, 0)):
        u = 1 - t; p = [left, left + 400, ox - 200, ox + w2]; q = [y, y - 34, y + 34, y - 6]
        f = lambda v: u**3*v[0] + 3*u*u*t*v[1] + 3*u*t*t*v[2] + t**3*v[3]
        b += leaf(f(p), f(q), -38 if up else 34, .3, '#7c9a4b' if up else '#5d7a3a')
    return o, b

def w02_dawn():
    R = random.Random(2)
    o = grad('g', [(0, '#5b8fa8'), (.35, '#f0c9a0'), (.6, '#f9dfae')]) + rgrad('s', [(0, '#fff6d8', .95), (.35, '#ffe9b0', .5), (1, '#ffe9b0', 0)])
    b = rect('url(#g)') + '<circle cx="760" cy="520" r="420" fill="url(#s)"/><circle cx="760" cy="520" r="92" fill="#fffaf0"/>'
    b += ridge('#a9b9a4', 600, [(45, 210, 0), (18, 90, 1)]) + ridge('#7fa08e', 660, [(38, 170, 2), (14, 70, 0)]) + ridge('#58857a', 725, [(26, 240, 4), (10, 60, 2)])
    # ต้นตาล
    for x, h, s in ((330, 210, 1), (420, 160, .8)):
        y = 745; b += f'<path d="M{x} {y} L{x+4} {y-h}" stroke="#2f5a52" stroke-width="{r1(9*s)}"/>'
        for a in range(-200, 21, 22):
            r = 52 * s; b += f'<path d="M{x+4} {y-h} L{r1(x+4+r*math.cos(math.radians(a)))} {r1(y-h+r*math.sin(math.radians(a)))}" stroke="#2f5a52" stroke-width="{r1(10*s)}" stroke-linecap="round"/>'
    # คันนา
    for i, c in enumerate(('#b9b84f', '#98a843', '#74933c', '#517a37')):
        b += ridge(c, 745 + i * 72, [(9 + 3 * i, 300 - 30 * i, i * 1.7)])
    for i in range(520):
        x = R.uniform(0, W); k = R.random(); y = 1090 - 100 * k; h = 60 + 40 * (1 - k)
        b += f'<path d="M{x:.0f} {y:.0f} q{R.uniform(-4,4):.0f} {-h/2:.0f} {R.uniform(-22,22):.0f} {-h:.0f}" stroke="{R.choice(["#3c662f","#5f8a3a","#7da143","#2f5629"])}" stroke-width="4" fill="none"/>'
    def ear(x0, y0, cx, cy, x1, y1, n, droop, s):
        e = f'<path d="M{x0} {y0} Q{cx} {cy} {x1} {y1}" stroke="#6d7f2c" stroke-width="{9*s}" fill="none" stroke-linecap="round"/>'
        px, py = x1, y1; a = math.atan2(y1 - cy, x1 - cx)
        for i in range(n):
            a += droop; qx, qy = px + 17 * s * math.cos(a), py + 17 * s * math.sin(a)
            e += f'<path d="M{r1(px)} {r1(py)} L{r1(qx)} {r1(qy)}" stroke="#8d8a30" stroke-width="4"/>'
            for sd in (-1, 1):
                e += f'<ellipse transform="translate({r1(qx)} {r1(qy)}) rotate({r1(math.degrees(a)+sd*28)}) translate({12*s} 0)" rx="{15*s}" ry="{6.5*s}" fill="{"#e3b23c" if sd>0 else "#cf962b"}"/>'
            px, py = qx, qy
        return e
    b += ear(1600, 1100, 1585, 700, 1690, 560, 15, .13, 1.1) + ear(1690, 1100, 1700, 800, 1800, 720, 13, .14, 1)
    b += ear(1010, 1100, 1000, 880, 930, 800, 12, -.14, .95)
    b += ear(1270, 1110, 1255, 800, 1165, 650, 13, -.13, 1.1)
    b += '<path d="M1356 752H1430V1100H1356Z" fill="#b08a4a"/><path d="M1404 752H1430V1100H1404Z" fill="#8c6a35"/><ellipse cx="1393" cy="752" rx="37" ry="11" fill="#dcbc7c"/>'
    b += '<path d="M1354 850H1432M1354 985H1432" stroke="#735528" stroke-width="7" stroke-linecap="round"/>'
    for i in range(16): b += f'<path d="M{1340+i*7} 1085 q{R.uniform(-4,4):.0f} -40 {R.uniform(-20,20):.0f} {-R.uniform(50,95):.0f}" stroke="{R.choice(["#3c662f","#5f8a3a","#2f5629"])}" stroke-width="4" fill="none"/>'
    b += place(bird(), 1396, 754, 1.35, flip=True)
    return o, b

def w03_night():
    R = random.Random(8)
    o = grad('g', [(0, '#0c1230'), (.6, '#1d2c5a'), (1, '#37477c')]) + rgrad('h', [(0, '#fdf3cf', .45), (.55, '#fdf3cf', .16), (1, '#fdf3cf', 0)])
    b = rect('url(#g)')
    for i in range(170):
        x, y = R.uniform(0, W), R.uniform(0, 860); b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{R.choice([1.2,1.6,2,2.8])}" fill="#fff" opacity="{R.uniform(.3,.95):.2f}"/>'
    b += '<circle cx="1130" cy="480" r="620" fill="url(#h)"/><circle cx="1130" cy="480" r="335" fill="#fbf0cc"/>'
    for x, y, r in ((960, 340, 46), (1050, 260, 24), (1300, 330, 58), (1370, 480, 30), (900, 520, 34), (1210, 215, 20)):
        b += f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ecdcae"/>'
    b += ridge('#18244b', 960, [(35, 260, 1), (12, 80, 0)]) + ridge('#0e1734', 1010, [(26, 190, 3), (9, 50, 0)])
    b += '<path d="M1960 610 C1700 720 1300 690 1000 735 C880 752 760 760 640 730" stroke="#2a1d2b" stroke-width="26" fill="none" stroke-linecap="round"/><path d="M1560 690 C1480 780 1420 800 1330 850" stroke="#2a1d2b" stroke-width="13" fill="none" stroke-linecap="round"/>'
    for a in ((650, 732, 190, .8, '#24505a'), (760, 752, 120, .7, '#1c4150'), (870, 752, -128, .55, '#2d6166'), (1345, 842, 130, .8, '#24505a'), (1420, 800, 40, .7, '#1c4150'),
              (1560, 690, -70, .95, '#2d6166'), (1680, 690, 50, .9, '#24505a'), (1760, 676, -50, 1, '#1c4150'), (1850, 650, 70, .8, '#2d6166')):
        b += leaf(*a, vo=.1)
    n = dict(t1='#3f5a45', t2='#587653', back='#6d8c5e', wing='#48664b', belly='#e6e3dc', cap='#b2583a')
    b += place(bird(n, sleep=True), 1005, 728, 1.35) + place(bird(n, sleep=True), 1226, 705, 1.35, flip=True)
    d, x, y, w, h, _ = text('z', 'Noto Looped Thai Bold', 60)
    for px, py, s, op in ((1140, 420, .7, .9), (1172, 365, 1, .75), (1215, 295, 1.35, .6)):
        b += f'<path transform="translate({px} {py}) rotate(-10) scale({s}) translate({r1(-x)} {r1(-y)})" d="{d}" fill="#5a6390" opacity="{op}"/>'
    return o, b

def w04_nest():
    R = random.Random(5)
    o = grad('g', [(0, '#dcebc0'), (1, '#8fc09a')], 1, 1) + grad('a', [(0, '#5f9a4c'), (1, '#2f6a3c')]) + grad('b', [(0, '#7db458'), (1, '#3f8145')])
    b = rect('url(#g)')
    for i in range(26):
        b += leaf(R.uniform(-100, W), R.uniform(-60, H), R.uniform(0, 360), R.uniform(1.2, 2.6), R.choice(['#b9d9a2', '#a5cf9b', '#c9e2ae']), vo=.25)
    b += '<path d="M560 -20 C760 130 1250 90 1960 190" stroke="#6b4a33" stroke-width="26" fill="none" stroke-linecap="round"/>'
    b += leaf(700, 70, 100, 1, '#4e8f4b') + leaf(1540, 135, 70, 1.15, '#4e8f4b') + leaf(1660, 150, 110, .9, '#6aa552') + leaf(850, 95, 60, .7, '#6aa552')
    b += '<path d="M1130 100 C1125 190 1110 230 1120 300" stroke="#54793a" stroke-width="13" fill="none"/>'
    # ใบหลัง -> ปุยรองรัง -> ลูกนก -> ใบหน้าที่เย็บติดกัน
    b += '<path d="M1120 262 C930 300 840 500 880 690 C930 900 1060 990 1125 1030 C1200 990 1340 900 1380 690 C1410 500 1310 300 1120 262 Z" fill="#28583a"/>'
    b += '<ellipse cx="1128" cy="600" rx="205" ry="70" fill="#e9dcc0"/>'
    for i in range(70):
        a = R.uniform(math.pi, 2 * math.pi); x, y = 1128 + 200 * math.cos(a), 590 + 62 * math.sin(a)
        b += f'<path d="M{x:.0f} {y:.0f} q{R.uniform(-20,20):.0f} -24 {R.uniform(-34,34):.0f} {R.uniform(-34,-6):.0f}" stroke="{R.choice(["#f5ecd6","#d8c49c","#fffaf0"])}" stroke-width="4" fill="none" stroke-linecap="round"/>'
    for x, y, s, r, op in ((1022, 552, 1.02, -10, True), (1238, 548, 1.02, 10, True), (1130, 520, 1.12, 0, False)):
        b += f'<g transform="translate({x} {y}) rotate({r}) scale({s})">{chick(op)}</g>'
    b += '<path d="M868 560 C960 640 1080 640 1150 612 C1190 760 1170 910 1125 1034 C1010 990 850 840 868 560 Z" fill="url(#a)"/>'
    b += '<path d="M1392 556 C1310 640 1200 650 1108 606 C1080 760 1090 910 1125 1034 C1250 990 1410 840 1392 556 Z" fill="url(#b)"/>'
    b += '<path d="M1385 590 C1330 760 1240 900 1128 1026" stroke="#fff" stroke-opacity=".28" stroke-width="5" fill="none"/><path d="M876 600 C930 780 1010 900 1118 1022" stroke="#fff" stroke-opacity=".2" stroke-width="5" fill="none"/>'
    for t in (.2, .42, .64):
        b += f'<path d="M{r1(1385-190*t)} {r1(590+330*t)} q-60 -10 -110 {r1(-60+50*t)}" stroke="#fff" stroke-opacity=".2" stroke-width="4" fill="none"/><path d="M{r1(876+170*t)} {r1(600+330*t)} q50 -10 80 -46" stroke="#fff" stroke-opacity=".16" stroke-width="4" fill="none"/>'
    # รอยเย็บ
    for i in range(8):
        y = 652 + i * 42; x = 1100 - 8 * math.sin(i / 7 * math.pi)
        b += f'<path d="M{x-26:.0f} {y+12} L{x+30:.0f} {y-10}" stroke="#fffaf0" stroke-width="7" stroke-linecap="round"/><circle cx="{x-26:.0f}" cy="{y+12}" r="6" fill="#20482f"/><circle cx="{x+30:.0f}" cy="{y-10}" r="6" fill="#2c5f38"/>'
    # แม่นกคาบด้าย เกาะกิ่งซ้าย
    b += '<path d="M400 640 C520 600 640 640 760 590" stroke="#6b4a33" stroke-width="17" fill="none" stroke-linecap="round"/>' + leaf(405, 640, 170, .8, '#4e8f4b') + leaf(500, 618, 120, .7, '#6aa552') + leaf(750, 592, 20, .5, '#6aa552')
    b += place(bird(), 610, 622, 1.3)
    b += '<path d="M776 444 C830 480 800 560 870 575 C930 590 930 700 990 690 C1040 684 1050 668 1074 664" stroke="#fffaf0" stroke-width="5" fill="none" stroke-linecap="round"/>'
    return o, b

def w05_stitch():
    n = 20; cols, rows = W // n, H // n; g = {}
    hx = lambda c: tuple(int(c[i:i+2], 16) for i in (1, 3, 5))
    def stamp(svg, gx, gy, gw, gh, box, pal):
        k = 8; sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, gw * k, gh * k); cr = cairo.Context(sf)
        doc = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}" width="{gw*k}" height="{gh*k}">{svg}</svg>'
        r = Rsvg.Rectangle(); r.width, r.height = gw * k, gh * k
        Rsvg.Handle.new_from_data(doc.encode()).render_document(cr, r); buf, st = sf.get_data(), sf.get_stride()
        for j in range(gh):
            for i in range(gw):
                cnt = {}
                for v in range(k):
                    for u in range(k):
                        q = (j * k + v) * st + (i * k + u) * 4
                        if buf[q + 3] > 128:
                            p = min(pal, key=lambda c: sum((a - b) ** 2 for a, b in zip(hx(c), (buf[q+2], buf[q+1], buf[q])))); cnt[p] = cnt.get(p, 0) + 1
                if sum(cnt.values()) > k * k * .45: g[gx + i, gy + j] = max(cnt, key=cnt.get)
    pal = [v for v in BASE.values()]
    b1 = re.sub(r'<circle cx="23[69]".*?/>', '', bird(dict(beak='#e9b949'), legs=False)); pal.append('#e9b949')
    stamp(b1, 34, 13, 39, 29, '32 14 287 217', pal)
    for c in ((61, 23), (62, 23), (61, 24), (62, 24)): g[c] = BASE['eye']     # ตาและขาปักทีละช่องให้คม
    for x in (51, 58):
        for y in range(37, 42): g[x, y] = BASE['leg']
        for x2 in (x - 1, x + 1, x + 2): g[x2, 41] = BASE['leg']
    A, B, C, D = '#e27a3f', '#f4efdf', '#e9b949', '#8aa653'
    for x in range(cols):                       # ลายขอบแบบผ้าทอ
        m = abs((x % 12) - 6); 
        for base, s in ((5, 1), (rows - 6, -1)):
            for dy in range(-3, 4):
                v = m + abs(dy)
                if v == 6 or v == 5 and dy == 0: g[x, base + dy] = A
                elif v == 4: g[x, base + dy] = B
                elif v <= 1: g[x, base + dy] = C
                elif m == 6 and abs(dy) >= 3 : g[x, base + dy] = D
            g[x, base - 5 * s] = C if x % 2 else A; g[x, base + 5 * s] = C if x % 2 else A
            g[x, base + 6 * s] = D if x % 4 < 2 else B
    for cx, cy in ((14, 18), (14, 36), (24, 27), (82, 18), (82, 36), (90, 27)):   # ดอกไม้เล็ก
        for dx, dy, c in ((0,0,C),(1,0,A),(-1,0,A),(0,1,A),(0,-1,A),(2,0,B),(-2,0,B),(0,2,B),(0,-2,B),(1,1,D),(-1,1,D),(1,-1,D),(-1,-1,D)): g[cx+dx, cy+dy] = c
    o = f'<pattern id="p" width="{n}" height="{n}" patternUnits="userSpaceOnUse"><rect width="{n}" height="{n}" fill="#1f2f57"/><path d="M0 0H{n}M0 0V{n}" stroke="#16233f" stroke-width="3"/><path d="M0 10H{n}M10 0V{n}" stroke="#263a69" stroke-width="2"/></pattern>'
    b = rect('url(#p)'); by = {}
    for (x, y), c in g.items(): by.setdefault(c, []).append((x, y))
    for c, cells in by.items():
        for d, w, op in (('M{a} {b}l14 14', 8, .82), ('M{c} {b}l-14 14', 8, 1)):
            b += f'<path d="' + ''.join(d.format(a=x*n+3, b=y*n+3, c=x*n+17) for x, y in cells) + f'" stroke="{c}" stroke-width="{w}" stroke-linecap="round" opacity="{op}" fill="none"/>'
    return o, b

def w06_line():
    o = grad('g', [(0, '#c4633c'), (1, '#9d4429')], 1, 1)
    b = rect('url(#g)') + '<circle cx="1180" cy="470" r="300" fill="#e59a5e" opacity=".55"/>'
    L = 'stroke="#fbeedd" stroke-width="11" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    b += (f'<path d="M-20 842 C260 812 420 870 640 838 C800 816 960 846 1130 838 C1400 826 1560 800 1700 834 C1800 856 1880 836 1940 826" {L}/>'
          f'<path d="M1086 742 L1070 838 M1180 744 L1184 838 M1070 838 l34 6 M1184 838 l36 4" {L}/>'
          '<path d="M880 540 L640 262 L690 244 L930 462 C1000 392 1096 380 1160 404 '
          'C1168 300 1256 246 1344 276 C1400 296 1428 340 1432 388 L1570 414 L1432 436 C1424 482 1404 508 1376 526 '
          f'C1396 660 1290 746 1130 746 C970 746 868 660 880 540 Z" {L}/>')
    b += ('<g stroke="#fbeedd" stroke-width="11" fill="none" stroke-linecap="round" stroke-linejoin="round">'
          '<path d="M900 540 C960 480 1090 490 1140 546 C1090 640 950 650 900 540 M960 556 C1010 584 1060 580 1096 558"/>'
          '<path d="M1160 404 C1240 392 1320 330 1432 388"/></g><circle cx="1346" cy="398" r="15" fill="#fbeedd"/>')
    return o, b

def w07_rain():
    R = random.Random(4)
    o = grad('g', [(0, '#2e4a5c'), (1, '#6f96a0')]) + grad('l', [(0, '#6fae5d'), (1, '#2f7350')], 1, 1)
    b = rect('url(#g)')
    def rain(n, op, w, l):
        d = ''
        for i in range(n):
            x, y, k = R.uniform(-50, W + 100), R.uniform(-60, 900), l * R.uniform(.6, 1.3); d += f'M{x:.0f} {y:.0f}l{-k*.25:.0f} {k:.0f}'
        return f'<path d="{d}" stroke="#d9edf2" stroke-width="{w}" opacity="{op}" fill="none" stroke-linecap="round"/>'
    b += rain(170, .22, 3, 50) + ridge('#3f6672', 850, [(24, 230, 0), (8, 70, 1)]) + ridge('#335663', 900, [(10, 300, 2)])
    b += rain(110, .34, 4, 70)
    for x, y, r in ((420, 1000, 90), (760, 960, 60), (1130, 1012, 210), (1600, 980, 80), (1790, 1040, 60), (200, 950, 40)):
        b += ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{r1(r*k)}" ry="{r1(r*k*.2)}" fill="none" stroke="#a9cbd2" stroke-width="4" opacity="{r1(1-k*.6)}"/>' for k in (.35, .7, 1))
    b += '<path d="M1500 1010 C1560 800 1540 560 1330 330" stroke="#3d7a4c" stroke-width="22" fill="none" stroke-linecap="round"/>'
    # ใบบอนเป็นร่ม
    b += '<path d="M1330 300 C1200 150 900 210 700 470 C640 545 640 590 660 610 C760 540 860 560 930 600 C1010 540 1110 545 1180 600 C1260 545 1360 550 1430 610 C1500 560 1570 560 1640 590 C1640 420 1520 230 1330 300 Z" fill="url(#l)"/>'
    b += '<g stroke="#cfe8b8" stroke-opacity=".45" stroke-width="6" fill="none" stroke-linecap="round"><path d="M1330 312 C1120 330 860 430 672 596"/><path d="M1330 312 C1190 370 1010 470 934 590"/><path d="M1330 312 C1270 400 1200 490 1181 588"/><path d="M1330 312 C1390 400 1420 500 1430 596"/><path d="M1330 312 C1460 370 1570 460 1630 574"/></g>'
    for x, y in ((668, 640), (932, 636), (1181, 640), (1432, 648), (1636, 622)):
        b += f'<path d="M{x} {y-22} C{x+20} {y+8} {x+14} {y+26} {x} {y+26} C{x-14} {y+26} {x-20} {y+8} {x} {y-22} Z" fill="#dff2f5" opacity=".9"/>'
    for x, y in ((900, 330), (1000, 300), (1160, 245), (1460, 330), (1540, 400), (820, 420)):
        b += f'<path d="M{x} {y} l-16 -26 M{x+10} {y-4} l0 -28 M{x+20} {y} l16 -24" stroke="#e4f3f6" stroke-width="5" stroke-linecap="round"/>'
    b += '<path d="M940 1010 C950 940 1050 925 1140 930 C1240 925 1320 950 1330 1010 Z" fill="#4b5f62"/><path d="M990 950 C1050 930 1200 926 1270 950" stroke="#7d9496" stroke-width="7" fill="none" stroke-linecap="round"/>'
    b += place(bird(), 1120, 932, 1.28)
    return o, b

def w08_shapes():
    T = 240; P = ['#e27a3f', '#e9b949', '#1f4a43', '#8aa653', '#f4efdf', '#2f7f86']
    R = random.Random(21); b = rect('#f4efdf'); taken = {(x, y) for x in (3, 4, 5) for y in (1, 2)}
    for gy in range(5):
        for gx in range(8):
            if (gx, gy) in taken: continue
            bg, fg, f2 = R.sample(P, 3); k = R.randrange(6); r = R.randrange(4) * 90
            s = {0: f'<path d="M0 0H240A240 240 0 0 1 0 240Z" fill="{fg}"/>',
                 1: f'<path d="M0 0A240 240 0 0 1 240 240A240 240 0 0 1 0 0Z" fill="{fg}"/><path d="M20 20L220 220" stroke="{bg}" stroke-width="6"/>',
                 2: f'<circle cx="120" cy="120" r="84" fill="{fg}"/><circle cx="120" cy="120" r="36" fill="{f2}"/>',
                 3: f'<path d="M0 120A120 120 0 0 1 240 120Z" fill="{fg}"/><path d="M0 240A120 120 0 0 1 240 240Z" fill="{f2}"/>',
                 4: f'<path d="M0 0H240L0 240Z" fill="{fg}"/>',
                 5: f'<path d="M0 0H120A120 120 0 0 1 0 120ZM240 240H120A120 120 0 0 1 240 120Z" fill="{fg}"/><circle cx="120" cy="120" r="26" fill="{f2}"/>'}[k]
            b += f'<g transform="translate({gx*T} {gy*T})"><rect width="240.5" height="240.5" fill="{bg}"/><g transform="rotate({r} 120 120)">{s}</g></g>'
    # นกจากรูปทรงพื้นฐาน ในช่อง 3x2 (720..1440, 240..720)
    b += '''<g transform="translate(720 240)"><rect width="720.5" height="480.5" fill="#1f4a43"/>
<path d="M60 40H130L330 240H190Z" fill="#8aa653"/><path d="M130 40H165L365 240H330Z" fill="#5d7a3a"/>
<path d="M260 420V450M250 450H290M340 420V450M330 450H370" stroke="#e27a3f" stroke-width="12" fill="none"/>
<path d="M130 240H490A180 180 0 0 1 310 420A180 180 0 0 1 130 240Z" fill="#f4efdf"/>
<path d="M130 240H350A110 110 0 0 1 130 240Z" fill="#8aa653"/><path d="M130 240H240V350A110 110 0 0 1 130 240Z" fill="#5d7a3a"/>
<path d="M370 240V180A120 120 0 0 1 610 180A120 120 0 0 1 490 300H400Z" fill="#f4efdf"/><path d="M370 180A120 120 0 0 1 610 180Z" fill="#e27a3f"/>
<path d="M606 180L700 210L588 250Z" fill="#e9b949"/><circle cx="540" cy="212" r="20" fill="#22262a"/><circle cx="547" cy="205" r="6" fill="#fff"/></g>'''
    return '', b

def w09_wires():
    R = random.Random(11)
    o = grad('g', [(0, '#3b2a5e'), (.4, '#b84a6b'), (.7, '#f08a55'), (1, '#fbc56d')])
    b = rect('url(#g)') + '<circle cx="1290" cy="800" r="190" fill="#ffe3a0" opacity=".9"/><circle cx="1290" cy="800" r="270" fill="#ffe3a0" opacity=".18"/>'
    far = 'M0 1080'; x = 0
    while x < W:
        w, h = R.choice([50, 70, 90, 60]), R.uniform(90, 250); far += f'V{1080-h:.0f}h{w}'; x += w
    b += f'<path d="{far}V1080Z" fill="#8c3d62" opacity=".55"/>'
    def prang(cx, y, s):
        d = [(0, -330), (6, -250), (20, -225), (26, -150), (40, -140), (46, -80), (66, -72), (72, -30), (104, -24), (110, 0)]
        return '<path d="M' + ' L'.join(f'{r1(cx+a*s)} {r1(y+c*s)}' for a, c in d + [(-a, c) for a, c in d[::-1]]) + 'Z" fill="#4a2350"/>'
    b += prang(900, 1010, 1.25) + prang(745, 1010, .6) + prang(1055, 1010, .6)
    b += '<path d="M560 1010 L560 960 L520 960 Q590 930 620 870 Q650 930 720 960 L680 960 L680 1010Z" fill="#4a2350"/><path d="M620 875V835" stroke="#4a2350" stroke-width="5"/>'
    b += '<path d="M0 1080V985H150V940H290V1000H420V965H560V1005H1230V960H1400V1000H1530V930H1690V985H1920V1080Z" fill="#2c1838"/>'
    for i in range(34):
        x, y = R.choice([20, 60, 100, 170, 210, 250, 440, 480, 520, 1250, 1290, 1330, 1550, 1590, 1640, 1720, 1770, 1820]), R.choice([1010, 1045]); b += f'<rect x="{x}" y="{y}" width="16" height="20" fill="#ffd27a" opacity=".8"/>'
    b += '<path d="M1720 1080V130" stroke="#2c1838" stroke-width="18" stroke-linecap="round"/>'
    wy = lambda i, x: (190, 262, 334, 406, 478)[i] + 150 * (1 - ((x - 860) / 860) ** 2) * .6
    for i in range(5):
        b += f'<path d="M-140 {r1(wy(i,-140))} ' + ' '.join(f'L{x} {r1(wy(i,x))}' for x in range(-100, 1721, 40)) + f' Q1830 {r1(wy(i,1720)+34)} 1960 {r1(wy(i,1720)+40)}" stroke="#2c1838" stroke-width="5" fill="none"/><circle cx="1720" cy="{r1(wy(i,1720))}" r="15" fill="#5a3a63"/>'
    dk = {k: '#2c1838' for k in BASE}; dk.update(back='#3a2147', wing='#2c1838', belly='#2c1838', eye='#f7a765')
    # นกเกาะเหมือนโน้ตดนตรี ตัวหนึ่งมีสี
    for x, i, f, c in ((430, 3, 0, 1), (560, 2, 0, 1), (690, 3, 1, 1), (830, 1, 0, 1), (1090, 2, 0, 0), (1240, 3, 1, 1), (1370, 1, 1, 1), (1500, 4, 0, 1), (965, 4, 1, 1), (270, 4, 0, 1)):
        b += place(bird(dk if c else None), x, wy(i, x) + 1, .5 if c else .8, flip=bool(f))
    return o, b

def w10_paper():
    cols = ['#f7d9a0', '#f2a65e', '#dd6f4a', '#a8475a', '#5f3a63', '#372c55', '#1f2242']
    cx, cy = 1040, 520; o = grad('g', [(0, '#fdeec7'), (1, '#f7c983')])
    b = rect('url(#g)') + '<circle cx="1190" cy="420" r="120" fill="#fffaf0" opacity=".85"/>'
    def blob(i, dy=0):
        r = 330 + i * 118; pts = []
        for k in range(120):
            a = k / 120 * 2 * math.pi
            q = r * (1 + .05 * math.sin(3 * a + i * 1.1) + .035 * math.sin(5 * a - i * .8) + .02 * math.sin(8 * a + i))
            pts.append((cx + q * 1.18 * math.cos(a), cy + dy + q * .82 * math.sin(a)))
        return f'M-60 -60H{W+60}V{H+60}H-60Z M' + ' '.join(f'{r1(x)} {r1(y)}' for x, y in pts) + 'Z'
    b += '<path d="M600 760 C760 650 860 700 960 720 C1100 640 1240 700 1500 640 V1080 H600Z" fill="#f3b873"/><path d="M600 830 C800 740 1000 800 1160 770 C1300 740 1400 760 1500 740 V1080 H600Z" fill="#e98f55"/>'
    for i, c in enumerate(cols[1:]):
        for dy, op in ((26, .07), (17, .09), (9, .12)): b += f'<path d="{blob(i, dy)}" fill="#1a0d20" fill-rule="evenodd" opacity="{op}"/>'
        b += f'<path d="{blob(i)}" fill="{c}" fill-rule="evenodd"/>'
        r = 330 + i * 118
        if 0 < i < 5:                           # ใบไม้กระดาษเกาะขอบแต่ละชั้น
            for a in (28 + i * 31, 152 + i * 23, 205 + i * 17, 330 - i * 14):
                t = math.radians(a); x, y = cx + r * 1.24 * math.cos(t), cy + r * .86 * math.sin(t)
                for d in (-36, 0, 36):
                    b += leaf(x + 3, y + 9, a + 180 + d, .5, '#1a0d20', vo=0).replace('<g ', '<g opacity=".18" ', 1) + leaf(x, y, a + 180 + d, .5, c, vo=.25)
    b += place(flying(), 1010, 545, 1.5, rot=-8, oy=140)
    return o, b


ALL = [('01-krajib-os', w01_name), ('02-rice-dawn', w02_dawn), ('03-moon-sleep', w03_night), ('04-leaf-nest', w04_nest), ('05-cross-stitch', w05_stitch),
       ('06-line-art', w06_line), ('07-rain', w07_rain), ('08-shapes', w08_shapes), ('09-wires-sunset', w09_wires), ('10-paper-cut', w10_paper)]

def main():
    out = sys.argv[1]; png = sys.argv[2] if len(sys.argv) > 2 else None
    for d in filter(None, (out, png)): os.makedirs(d, exist_ok=True)
    import wallpapers2
    only = sys.argv[3].split(',') if len(sys.argv) > 3 else None
    for name, fn in ALL + wallpapers2.ALL:
        if only and name[:2] not in only: continue
        defs, body = fn()
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{defs}</defs>{body}</svg>\n'
        with open(f'{out}/{name}.svg', 'w', encoding='utf-8') as f: f.write(svg)
        if png:
            sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); r = Rsvg.Rectangle(); r.width, r.height = W, H
            Rsvg.Handle.new_from_data(svg.encode()).render_document(cairo.Context(sf), r); sf.write_to_png(f'{png}/{name}.png')

if __name__ == '__main__': main()
