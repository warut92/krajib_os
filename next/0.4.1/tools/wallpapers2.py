"""วอลเปเปอร์ชุดที่ 2 (แบบ 11-20) เรียกใช้ผ่าน wallpapers.py"""
import math, random
import cairo
from gi.repository import Rsvg
from wallpapers import BASE, H, W, bird, flying, grad, leaf, place, r1, rect, rgrad, ridge

rad = math.radians

def raster(body, w, h, box=None, defs=''):
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); r = Rsvg.Rectangle(); r.width, r.height = w, h
    doc = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box or f"0 0 {w} {h}"}" width="{w}" height="{h}"><defs>{defs}</defs>{body}</svg>'
    Rsvg.Handle.new_from_data(doc.encode()).render_document(cairo.Context(sf), r)
    b, st = bytes(sf.get_data()), sf.get_stride()
    return lambda x, y: (b[y*st+x*4+2], b[y*st+x*4+1], b[y*st+x*4])


# ---------- แบบไทย ----------
FL = 'M0 0 C-6 -24 14 -44 38 -40 C46 -39 50 -36 54 -44 C58 -34 64 -28 72 -27 C80 -27 84 -30 90 -40 C92 -33 96 -32 102 -36 C118 -46 126 -62 154 -76 C146 -38 130 -4 98 14 C64 30 18 26 0 0 Z'
def flame(x, y, rot, s, fill, line, flip=False):
    """กนกหนึ่งตัว"""
    return (f'<g transform="translate({r1(x)} {r1(y)}) rotate({r1(rot)}) scale({s:.2f} {-s if flip else s:.2f})"><path d="{FL}" fill="{fill}"/>'
            f'<path d="M34 -8 C34 -18 20 -18 18 -7 C17 8 40 12 50 -2 M46 -24 C62 -8 84 -8 104 -22 C116 -31 126 -42 136 -54 M56 12 C76 12 96 2 110 -12" stroke="{line}" stroke-width="4" fill="none" stroke-linecap="round"/></g>')

def vine(cx, cy, R, a0, turns, d, fill, line, n=15):
    """ก้านขดเครือเถา มีกนกแตกออกตามก้าน"""
    P = []
    N = 90
    for i in range(N + 1):
        t = i / N; r = R * (1 - t) ** .8 + R * .1; a = rad(a0) + d * t * turns * 2 * math.pi
        P.append((cx + r * math.cos(a), cy + r * math.sin(a), t))
    o = ''.join(f'<path d="M{r1(p[0])} {r1(p[1])}L{r1(q[0])} {r1(q[1])}" stroke-width="{r1(max(4, R*.065*(1-p[2])+3))}"/>' for p, q in zip(P, P[1:]))
    o = f'<g stroke="{fill}" stroke-linecap="round">{o}</g>'
    for k in range(n):
        i = int(4 + k * (N - 14) / n); x, y, t = P[i]; x2, y2, _ = P[i + 1]
        h = math.degrees(math.atan2(y2 - y, x2 - x)); s = R / 250 * (1 - .55 * t)
        o += flame(x, y, h - d * 48, s, fill, line, flip=d < 0)
        if k % 2: o += flame(x, y, h + d * 40, s * .55, fill, line, flip=d > 0)
    x, y, _ = P[-1]
    return o + ''.join(f'<circle cx="{r1(x+R*.05*math.cos(rad(a)))}" cy="{r1(y+R*.05*math.sin(rad(a)))}" r="{r1(R*.045)}" fill="{fill}"/>' for a in range(0, 360, 60)) + f'<circle cx="{r1(x)}" cy="{r1(y)}" r="{r1(R*.035)}" fill="{line}"/>'

def petals(cx, cy, r0, r1_, n, fill, off=0, w=.52, stroke=''):
    """กลีบบัวเรียงรอบวง"""
    a = math.pi / n * w * 2; m = r0 + (r1_ - r0) * .5; d = ''
    for i in range(n):
        t = 2 * math.pi * (i + off) / n
        p = lambda r, da: f'{r1(cx + r * math.cos(t + da))} {r1(cy + r * math.sin(t + da))}'
        d += f'M{p(r0, -a*.75)}C{p(m, -a*1.15)} {p(m + (r1_-r0)*.25, -a*.5)} {p(r1_, 0)}C{p(m + (r1_-r0)*.25, a*.5)} {p(m, a*1.15)} {p(r0, a*.75)}Z'
    return f'<path d="{d}" fill="{fill}" {stroke}/>'

def w11_lacquer():
    G, K = 'url(#au)', '#140d0b'
    o = grad('au', [(0, '#f6dc8c'), (.5, '#d9a441'), (1, '#b67a26')], 1, 1).replace('x1="0"', 'gradientUnits="userSpaceOnUse" x1="0"').replace('x2="1" y2="1"', 'x2="1920" y2="1080"') + rgrad('v', [(0, '#5a1d14', .9), (1, '#5a1d14', 0)])
    b = rect(K) + '<circle cx="960" cy="520" r="700" fill="url(#v)"/>'
    R = random.Random(1); V_seen = []
    V = ((345, 700, 225, 75, -1, 19), (330, 250, 190, -60, 1, 17), (85, 480, 100, 20, -1, 11), (70, 960, 95, -40, 1, 10), (520, 985, 66, 200, 1, 9), (610, 95, 75, 100, -1, 9))
    half = ''.join(vine(x, y, q, a, 1.45, d, G, K, n) for x, y, q, a, d, n in V)
    for _ in range(900):                        # ดอกไม้ร่วงในช่องว่าง
        x, y = R.uniform(15, 640), R.uniform(15, 1065)
        if all(math.hypot(x - a[0], y - a[1]) > a[2] * 1.5 + 14 for a in V) and all(math.hypot(x - u, y - v) > 46 for u, v in V_seen) and not (x > 470 and 330 < y < 930):
            V_seen.append((x, y)); half += f'<path transform="translate({x:.0f} {y:.0f})" d="M0 -13Q3 -3 13 0Q3 3 0 13Q-3 3 -13 0Q-3 -3 0 -13Z" fill="{G}"/>'
    # ซุ้มเรือนแก้ว ขอบเป็นเปลวกนก
    A = [(720, 905), (470, 640), (640, 330), (960, 130)]
    f = lambda t: [sum(c * q[k] for c, q in zip(((1-t)**3, 3*(1-t)**2*t, 3*(1-t)*t*t, t**3), A)) for k in (0, 1)]
    arch = 'M' + 'C'.join((f'{A[0][0]} {A[0][1]}', ' '.join(f'{x} {y}' for x, y in A[1:])))
    for k in range(17):
        t = .02 + k * .056; x, y = f(t); u, v = f(t + .01); h = math.degrees(math.atan2(v - y, u - x))
        half += flame(x, y, h - 34, .62 + .22 * math.sin(math.pi * t), G, K)
    band = f'<path d="{arch}" stroke="{K}" stroke-width="40" fill="none"/><path d="{arch}" stroke="{G}" stroke-width="28" fill="none"/><path d="{arch}" stroke="{K}" stroke-width="13" fill="none"/><path d="{arch}" stroke="{G}" stroke-width="8" stroke-dasharray="0 17" stroke-linecap="round" fill="none"/>'
    b += half + f'<g transform="translate(1920 0) scale(-1 1)">{half}</g>'
    b += f'<path d="{arch}C1280 330 1450 640 1200 905Z" fill="#4a1812"/>'
    b += band + f'<g transform="translate(1920 0) scale(-1 1)">{band}</g>'
    b += f'<path d="M960 20C940 70 925 95 925 128C925 158 960 170 960 170C960 170 995 158 995 128C995 95 980 70 960 20Z" fill="{G}" stroke="{K}" stroke-width="5"/><path d="M960 70C950 98 944 110 944 126C944 142 960 150 960 150C960 150 976 142 976 126C976 110 970 98 960 70Z" fill="{K}"/>'
    # ฐานบัวหงาย-บัวคว่ำ
    def row(y0, y1, x0, x1, n):
        w = (x1 - x0) / n; q = ''
        for i in range(n):
            c = x0 + w * (i + .5); m = (y0 + y1) / 2; e = lambda k: f'M{r1(c-w*.42*k)} {y0}C{r1(c-w*.55*k)} {r1(m)} {r1(c-w*.2*k)} {r1(y0+(y1-y0)*.8*k)} {r1(c)} {r1(y0+(y1-y0)*k)}C{r1(c+w*.2*k)} {r1(y0+(y1-y0)*.8*k)} {r1(c+w*.55*k)} {r1(m)} {r1(c+w*.42*k)} {y0}Z'
            q += f'<path d="{e(1)}" fill="{G}"/><path d="{e(.62)}" fill="{K}"/>'
        return q
    b += f'<rect x="650" y="880" width="620" height="200" fill="{K}"/>'
    for x0, y0, h in ((680, 886, 18), (740, 962, 14), (720, 982, 10), (640, 1048, 32)): b += f'<rect x="{x0}" y="{y0}" width="{1920-2*x0}" height="{h}" fill="{G}"/>'
    b += row(958, 908, 700, 1220, 13) + row(996, 1044, 680, 1240, 14)
    # นกบนฐานบัว
    g = dict(t1=G, t2=G, back=G, wing=G, belly=G, cap=G, beak=G, eye=K, leg=G)
    B = bird(g).replace('fill="url(#au)"', f'fill="{G}" stroke="{K}" stroke-width="4"')
    sc = ''.join(f'<path d="M{x} {y} q8 11 16 0" stroke="{K}" stroke-width="2.6" fill="none"/>' for y in range(136, 184, 11) for x in range(118 + (y // 11 % 2) * 8, 236, 16) if ((x+8-178)/64)**2 + ((y+5-134)/52)**2 < 1 and y > 150 - max(0, x - 186) * .9)
    fe = f'<path d="M126 124 C140 134 158 134 172 126 M130 133 C144 142 156 140 166 134 M52 34 L132 108 M66 30 L144 98 M192 66 C202 48 232 44 250 60 M206 54 l6 -10 M224 50 l2 -10" stroke="{K}" stroke-width="3" fill="none"/>'
    b += place(B + sc + fe, 972, 890, 1.95)
    return o, b

def w12_prajamyam():
    R, Y, C, E, N = '#7a1f26', '#e3b04b', '#f6ead0', '#2f7a5c', '#1d2d5c'
    def flower(x, y, s, a=E, c2=C):
        f = lambda r, w: ''.join(f'<path transform="rotate({k*90})" d="M0 0 C{-w} {-r*.35} {-w*.8} {-r*.62} 0 {-r} C{w*.8} {-r*.62} {w} {-r*.35} 0 0Z" ' for k in range(4))
        g = ''.join(f'<path transform="rotate({45+k*90})" d="M0 0 C-14 -14 -12 -30 0 -42 C12 -30 14 -14 0 0Z" fill="{a}" stroke="{Y}" stroke-width="3"/>' for k in range(4))
        return f'<g transform="translate({x} {y}) scale({s})">{g}' + f(68, 34).replace('d="M', f'fill="{Y}" d="M').replace('" <', '"/><').rstrip() + '/>' + f(52, 22).replace('d="M', f'fill="{c2}" d="M').replace('" <', '"/><').rstrip() + '/>' + f(34, 11).replace('d="M', f'fill="{R}" d="M').replace('" <', '"/><').rstrip() + f'/><circle r="13" fill="{Y}"/><circle r="6" fill="{R}"/></g>'
    o = (f'<pattern id="p" width="192" height="216" patternUnits="userSpaceOnUse"><rect width="192" height="216" fill="{R}"/>'
         f'<path d="M96 0L192 108L96 216L0 108Z" fill="#6a181f"/><path d="M96 0L192 108L96 216L0 108Z" fill="none" stroke="{Y}" stroke-width="5"/><path d="M96 14L179 108L96 202L13 108Z" fill="none" stroke="{Y}" stroke-width="2" opacity=".7"/>'
         + flower(96, 108, .95) + ''.join(flower(x, y, .5, N) for x in (0, 192) for y in (0, 216)) + '</pattern>' + rgrad('d', [(0, '#2b080c', 0), (1, '#2b080c', .62)]) + rgrad('n', [(0, '#2f4a8c', 1), (1, '#17244c', 1)]))
    b = rect('url(#p)') + rect('url(#d)')
    x, y = 1040, 540
    b += f'<circle cx="{x}" cy="{y}" r="452" fill="#2b080c" opacity=".35"/>'
    b += petals(x, y, 330, 452, 28, Y, 0, .56) + petals(x, y, 330, 436, 28, E, 0, .44) + petals(x, y, 330, 408, 28, C, 0, .3) + petals(x, y, 330, 384, 28, '#c8473a', 0, .18)
    b += f'<circle cx="{x}" cy="{y}" r="356" fill="{Y}"/><circle cx="{x}" cy="{y}" r="344" fill="{R}"/>'
    b += ''.join(f'<circle cx="{r1(x+327*math.cos(rad(a)))}" cy="{r1(y+327*math.sin(rad(a)))}" r="9" fill="{C if a%18 else Y}"/>' for a in range(0, 360, 9))
    b += f'<circle cx="{x}" cy="{y}" r="310" fill="{Y}"/><circle cx="{x}" cy="{y}" r="300" fill="url(#n)"/>'
    b += f'<path d="M790 706 C900 676 1060 728 1288 703" stroke="{Y}" stroke-width="14" fill="none"/>'
    for a in ((850, 696, 70, .42), (900, 696, -110, .42), (1185, 707, 80, .45), (1215, 705, -70, .5), (1130, 708, 125, .42)): b += leaf(*a, '#3f8f66', Y, .6)
    for px, py, s in ((900, 640, .3), (1240, 590, .36), (1215, 385, .42), (1010, 310, .34)): b += flower(px, py, s, '#c8473a')
    return o, b + place(bird(dict(beak=Y)), 1010, 700, 1.65)

def w13_canal():
    R = random.Random(3)
    o = grad('g', [(0, '#7fb6c4'), (.5, '#f3d9b4'), (.62, '#f8c99a')]) + grad('w', [(0, '#d9b48f'), (.25, '#6d9d9a'), (1, '#1f5560')]) + grad('rf', [(0, '#b9532f'), (1, '#7f2f22')])
    b = rect('url(#g)') + '<circle cx="1210" cy="400" r="95" fill="#fff4d6"/><circle cx="1210" cy="400" r="150" fill="#fff4d6" opacity=".3"/>'
    b += ridge('#9fb7a0', 560, [(28, 190, 0), (12, 70, 1)]) + ridge('#6f9a80', 610, [(18, 120, 2), (12, 45, 0)])
    def palm(x, y, h, s, c, lean=30):
        q = f'<path d="M{x} {y} Q{x+lean*.1} {y-h*.6} {x+lean} {y-h}" stroke="{c}" stroke-width="{r1(15*s)}" fill="none"/>'
        for a in (-172, -145, -112, -75, -40, -12, 14, 166):
            L = 140 * s; ex, ey = L * math.cos(rad(a)), L * math.sin(rad(a)) + 55 * s
            q += f'<path d="M{x+lean} {y-h} Q{r1(x+lean+ex*.6)} {r1(y-h+ey-95*s)} {r1(x+lean+ex)} {r1(y-h+ey)} Q{r1(x+lean+ex*.5)} {r1(y-h+ey-55*s)} {x+lean} {y-h}Z" fill="{c}"/>'
        return q
    b += palm(300, 700, 430, 1.05, '#2f6b52') + palm(905, 690, 330, .8, '#4a8468', -30) + palm(1000, 690, 260, .7, '#4a8468', 24) + palm(1810, 700, 470, 1.1, '#2f6b52', -40)
    b += f'<rect y="690" width="{W}" height="400" fill="url(#w)"/>' + ridge('#3f7a55', 0, []).replace('M-40', 'M-40') .replace(f'{H}', '700').replace(' 0', ' 672')
    def house(x, y, s):
        """เรือนไทย มองด้านจั่ว ฐานเสาอยู่ที่ y"""
        h = ''.join(f'<rect x="{a}" y="-150" width="15" height="190" fill="#4b2c20"/>' for a in (-150, -55, 45, 140))
        h += '<rect x="-215" y="-168" width="430" height="22" fill="#5d3827"/>'
        h += '<path d="M-150 -168L-132 -352H132L150 -168Z" fill="#a8663c"/>'
        for a in (-100, -33, 33, 100): h += f'<path d="M{a} -168L{a*.9:.0f} -352" stroke="#7a4527" stroke-width="6"/>'
        h += '<path d="M-146 -262H146" stroke="#7a4527" stroke-width="7"/><path d="M-30 -178V-300H30V-178Z" fill="#3c2219"/><path d="M0 -178V-300" stroke="#a8663c" stroke-width="4"/>'
        h += '<path d="M-205 -318 C-120 -372 -45 -480 0 -640 C45 -480 120 -372 205 -318 L185 -300 H-185Z" fill="url(#rf)"/>'
        h += '<path d="M-128 -338 C-72 -390 -28 -470 0 -560 C28 -470 72 -390 128 -338Z" fill="#c98a52"/>'
        for q in (-395, -440, -485): w = (q + 575) * .56; h += f'<path d="M{-w:.0f} {q}H{w:.0f}" stroke="#8a512e" stroke-width="5"/>'
        h += '<path d="M0 -560V-338" stroke="#8a512e" stroke-width="6"/>'
        h += '<path d="M-205 -318 C-120 -372 -45 -480 0 -648 C45 -480 120 -372 205 -318 C222 -308 236 -318 238 -336" stroke="#e7b96a" stroke-width="13" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M-205 -318 C-222 -308 -236 -318 -238 -336" stroke="#e7b96a" stroke-width="13" fill="none" stroke-linecap="round"/><path d="M0 -640V-690" stroke="#e7b96a" stroke-width="9" stroke-linecap="round"/>'
        return f'<g transform="translate({x} {y}) scale({s})">{h}</g>'
    hs = house(700, 712, .72) + house(480, 735, 1)
    b += f'<g opacity=".22" transform="translate(0 1490) scale(1 -1)">{hs}</g>' + hs
    # บันไดท่าน้ำ
    b += '<path d="M600 590L690 790M640 590L730 790" stroke="#4b2c20" stroke-width="10"/>' + ''.join(f'<path d="M{605+i*18} {612+i*40}H{655+i*18}" stroke="#6d4430" stroke-width="10"/>' for i in range(5))
    for i in range(60):
        x, y = R.uniform(0, W), 730 + 340 * R.random() ** 1.2; L = 30 + (y - 720) * .35
        b += f'<path d="M{x:.0f} {y:.0f}h{L:.0f}" stroke="#fff1d8" stroke-width="{2+(y-720)/110:.1f}" opacity="{R.uniform(.12,.4):.2f}" stroke-linecap="round"/>'
    # เรือพายบรรทุกผลไม้
    b += '<ellipse cx="1240" cy="968" rx="470" ry="26" fill="#123c46" opacity=".45"/>'
    for x, y, r, c in ((1130, 855, 36, '#e27a3f'), (1190, 850, 40, '#f0b53c'), (1252, 852, 38, '#e27a3f'), (1160, 815, 34, '#f0b53c'), (1222, 812, 36, '#d9502f'), (1310, 858, 34, '#7fa63e'), (1362, 860, 34, '#7fa63e'), (1336, 822, 33, '#95ba4d')):
        b += f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/><circle cx="{x-10}" cy="{y-12}" r="{r*.22:.0f}" fill="#fff" opacity=".4"/>'
    b += '<path d="M770 812 C860 868 960 880 1240 880 C1500 880 1610 864 1716 800 C1690 920 1560 968 1240 968 C930 968 810 930 770 812Z" fill="#7a4426"/><path d="M770 812 C860 868 960 880 1240 880 C1500 880 1610 864 1716 800 L1710 826 C1600 886 1500 902 1240 902 C960 902 860 890 776 836Z" fill="#a9683a"/>'
    b += place(bird(), 895, 868, 1.05, flip=True)
    for x, y, s in ((230, 960, 1), (390, 1030, 1.25), (1560, 1035, 1.1)):     # บัว
        b += f'<g transform="translate({x} {y}) scale({s})"><ellipse rx="88" ry="20" fill="#3d8257"/><ellipse cx="96" cy="14" rx="56" ry="13" fill="#2f6b4a"/><path d="M0 -4C-62 -18 -66 -50 -58 -62C-30 -54 -12 -30 0 -4C12 -30 30 -54 58 -62C66 -50 62 -18 0 -4Z" fill="#e58aa5"/><path d="M0 -4C-32 -30 -34 -62 -22 -82C-6 -66 0 -40 0 -4C0 -40 6 -66 22 -82C34 -62 32 -30 0 -4Z" fill="#f3b0c3"/><path d="M0 -4C-17 -34 -15 -66 0 -90C15 -66 17 -34 0 -4Z" fill="#fbd5de"/></g>'
    return o, b


# ---------- แบบอื่น ----------
def w14_ratchaphruek():
    R = random.Random(9)
    o = grad('g', [(0, '#3f8fa3'), (1, '#bfe0d2')])
    b = rect('url(#g)')
    for i in range(22): b += f'<circle cx="{R.uniform(0,W):.0f}" cy="{R.uniform(0,H):.0f}" r="{R.uniform(40,130):.0f}" fill="#fff6c9" opacity="{R.uniform(.05,.14):.2f}"/>'
    def raceme(x, y, L, s, fade=1):
        q = f'<g opacity="{fade}"><path d="M{x} {y}q{12*s:.0f} {L/2:.0f} 0 {L}" stroke="#7d9a3c" stroke-width="{4*s:.1f}" fill="none"/>'; n = int(L / (15 * s))
        for i in range(n):
            t = i / n; px = x + 24 * s * t * (1 - t) + (-1, .15, 1, -.3)[i % 4] * 44 * s * (1 - t * .85); py = y + L * t + 14; r = 25 * s * (1 - t * .55)
            if t > .78: q += f'<circle cx="{r1(px)}" cy="{r1(py)}" r="{r1(r*.55)}" fill="#d9c83c"/>'; continue
            a0 = R.uniform(0, 72); c = R.choice(['#ffd93b', '#fcc921', '#ffe569'])
            q += ''.join(f'<ellipse transform="translate({r1(px)} {r1(py)}) rotate({r1(a0+k*72)}) translate({r1(r*.62)} 0)" rx="{r1(r*.66)}" ry="{r1(r*.44)}" fill="{c}"/>' for k in range(5)) + f'<circle cx="{r1(px)}" cy="{r1(py)}" r="{r1(r*.22)}" fill="#c9762a"/>'
        return q + '</g>'
    for x, L in ((260, 380), (430, 300), (980, 300), (1150, 380), (1560, 470), (1880, 480), (90, 300)): b += raceme(x, -30, L, .8, .45)
    b += '<g transform="translate(0 95)">'
    b += '<path d="M1960 300 C1700 330 1500 250 1240 300 C1000 345 800 260 560 330" stroke="#5f4632" stroke-width="28" fill="none" stroke-linecap="round"/>'
    for a in ((575, 326, 150, .9), (640, 312, -120, .8), (760, 300, -65, .9), (1260, 298, -115, 1), (1400, 275, -60, .9), (1530, 275, -110, .95), (1700, 296, -55, 1), (1840, 308, -120, .9)): b += leaf(*a, R.choice(['#3f8a52', '#5aa35a', '#2f7549']))
    for x, y, L, s in ((620, 318, 330, .95), (780, 300, 470, 1.15), (1310, 290, 420, 1.1), (1450, 275, 600, 1.3), (1610, 285, 430, 1.1), (1770, 305, 560, 1.3), (1900, 305, 400, 1.1)): b += raceme(x, y, L, s)
    for i in range(22):
        x, y = R.uniform(400, 1850), R.uniform(760, 1050); b += f'<ellipse transform="translate({x:.0f} {y:.0f}) rotate({R.uniform(0,180):.0f})" rx="13" ry="8" fill="#ffd93b" opacity=".85"/>'
    return o, b + place(bird(), 1040, 326, 1.35) + '</g>'

def w15_space():
    R = random.Random(15)
    o = grad('g', [(0, '#150b36'), (.55, '#3a1a63'), (1, '#7a2f74')], 1, 1) + grad('p', [(0, '#f7b267'), (1, '#c4476a')], 1, 1) + grad('q', [(0, '#7fe0d0'), (1, '#2a6f97')], 1, 1)
    b = rect('url(#g)')
    for i in range(240): b += f'<circle cx="{R.uniform(0,W):.0f}" cy="{R.uniform(0,H):.0f}" r="{R.choice([1.3,1.8,2.4,3.2])}" fill="#fff" opacity="{R.uniform(.3,1):.2f}"/>'
    for x, y, s in ((520, 220, 1), (1650, 700, .8), (860, 900, .7), (1250, 130, .8)): b += f'<path transform="translate({x} {y}) scale({s})" d="M0 -26Q3 -3 26 0Q3 3 0 26Q-3 3 -26 0Q-3 -3 0 -26Z" fill="#fff3c4"/>'
    b += '<g transform="translate(1500 290) rotate(-18)"><path d="M-300 0A300 70 0 0 1 300 0" stroke="#f3d8a0" stroke-width="22" fill="none"/><circle r="170" fill="url(#p)"/><path d="M-160 -56Q0 -20 160 -56M-169 10Q0 52 169 10M-140 96Q0 130 140 96" stroke="#fff" stroke-opacity=".22" stroke-width="16" fill="none"/><path d="M-300 0A300 70 0 0 0 300 0" stroke="#f3d8a0" stroke-width="22" fill="none"/></g>'
    b += '<circle cx="560" cy="1190" r="420" fill="url(#q)"/><ellipse cx="450" cy="900" rx="80" ry="24" fill="#fff" opacity=".18"/><ellipse cx="680" cy="960" rx="110" ry="32" fill="#fff" opacity=".14"/><ellipse cx="420" cy="1010" rx="60" ry="20" fill="#fff" opacity=".14"/><circle cx="440" cy="480" r="46" fill="#cfd3ea"/><circle cx="428" cy="468" r="10" fill="#a9aed0"/><circle cx="458" cy="494" r="7" fill="#a9aed0"/>'
    for i, c in enumerate(('#ff8a5c', '#ffd166', '#8ce0c8')): b += f'<path d="M{380+i*30} {770+i*28} Q650 {740+i*22} 850 {606+i*24}" stroke="{c}" stroke-width="16" fill="none" stroke-linecap="round" opacity=".85"/>'
    bub = '<circle cx="288" cy="108" r="92" fill="#cfe9ff" opacity=".2"/><circle cx="288" cy="108" r="92" fill="none" stroke="#e8f5ff" stroke-width="7"/><path d="M226 72 Q242 44 272 36" stroke="#fff" stroke-width="9" fill="none"/><path d="M212 160 Q236 196 276 200" stroke="#e27a3f" stroke-width="16" fill="none"/>'
    return o, b + place(flying() + bub, 1010, 580, 1.55, rot=-14, oy=140)

def w16_pixel():
    n = 15; w, h = W // n, H // n; R = random.Random(6); s = ''
    for i, c in enumerate(('#3f7fd0', '#5593dc', '#6fa9e6', '#8dc0ee', '#aed6f4', '#cfe9f7')): s += f'<rect y="{i*9}" width="{w}" height="30" fill="{c}"/>'
    s += '<circle cx="104" cy="14" r="7" fill="#ffe27a"/><circle cx="104" cy="14" r="5" fill="#fff2b0"/>'
    for x, y in ((14, 12), (50, 7), (78, 17), (118, 25)): s += f'<path fill="#fff" d="M{x} {y}h16v3h-16zM{x+3} {y-2}h9v3h-9zM{x+5} {y-4}h5v3h-5z"/><path fill="#d5e8f5" d="M{x} {y+3}h16v1h-16z"/>'
    s += f'<path fill="#6aa9a0" d="M0 48L16 32L28 42L44 26L62 46L80 34L96 46L112 30L128 44V72H0Z"/><path fill="#4f9169" d="M0 54Q16 42 34 52T70 50T104 50T128 48V72H0Z"/>'
    s += f'<rect y="60" width="{w}" height="12" fill="#8a5a34"/><rect y="60" width="{w}" height="3" fill="#5fb443"/><rect y="60" width="{w}" height="1" fill="#8ad65b"/>'
    for i in range(70): s += f'<rect x="{R.randrange(w)}" y="{R.randrange(65,72)}" width="{R.choice([1,2,3])}" height="1" fill="{R.choice(["#6d4426","#a87345"])}"/>'
    for x in range(0, w, 3): s += f'<rect x="{x}" y="63" width="{R.choice([1,2])}" height="1" fill="#5fb443"/>'
    for x in range(52, 82, 6): s += f'<rect x="{x}" y="47" width="6" height="6" fill="#7a4a2a"/><rect x="{x}" y="47" width="5" height="5" fill="#c98548"/><rect x="{x+1}" y="48" width="3" height="3" fill="#dda05f"/>'
    for x in (92, 99, 106): s += f'<path fill="#b87a14" d="M{x} 39h4v6h-4z"/><path fill="#ffd23f" d="M{x+1} 38h2v8h-2zM{x} 40h4v4h-4z"/><path fill="#fff3b0" d="M{x+1} 40h1v3h-1z"/>'
    for x, k in ((24, 12), (119, 9)): s += f'<rect x="{x}" y="{60-k}" width="3" height="{k}" fill="#6d4426"/><path fill="#2f7a43" d="M{x-6} {61-k}h15v-5h-2v-4h-3v-3h-5v3h-3v4h-2z"/><path fill="#4fa557" d="M{x-4} {57-k}h8v-3h-2v-3h-3v3h-3z"/>'
    for x, c in ((40, '#ff6b6b'), (46, '#ffd23f'), (90, '#ff9ecb'), (84, '#ff6b6b'), (14, '#fff')): s += f'<path fill="#3f8f3f" d="M{x} 57h1v3h-1z"/><path fill="{c}" d="M{x-1} 55h3v1h-3zM{x} 54h1v3h-1z"/>'
    px = raster(f'<g shape-rendering="crispEdges">{s}</g>', w, h)
    k = 10; bw, bh = 40, 29                                      # ตัวนก: ย่อจากภาพใหญ่ สีที่มากสุดในช่อง
    B = raster('<rect x="0" y="0" width="400" height="300" fill="#ff00ff"/>' + bird(legs=False).replace('r="2.6"', 'r="0"').replace('r="8"', 'r="0"'), bw * k, bh * k, '30 14 287 208')
    g = {(x, y): px(x, y) for x in range(w) for y in range(h)}; ox, oy = 48, 18
    hx = lambda c: tuple(int(c[i:i+2], 16) for i in (1, 3, 5)); pal = [hx(c) for c in BASE.values()] + [(255, 0, 255)]
    for y in range(bh):
        for x in range(bw):
            c = {}
            for v in range(1, k, 2):
                for u in range(1, k, 2):
                    q = min(pal, key=lambda p: sum((a - b) ** 2 for a, b in zip(p, B(x*k+u, y*k+v)))); c[q] = c.get(q, 0) + 1
            m = max(c, key=c.get)
            if m != (255, 0, 255): g[ox + x, oy + y] = m
    ey, ex = oy + 9, ox + 28
    for dx in (0, 1):
        for dy in (0, 1, 2): g[ex + dx, ey + dy] = hx(BASE['eye'])
    g[ex + 1, ey] = (255, 255, 255)
    for x in (ox + 18, ox + 24):
        for y in range(oy + 24, 47): 
            if y >= oy + 25: g[x, y] = hx(BASE['leg'])
        for d in (0, 1, 2): g[x + d, 46] = hx(BASE['leg'])
    by = {}
    for y in range(h):
        x = 0
        while x < w:
            c = g[x, y]; x0 = x
            while x < w and g[x, y] == c: x += 1
            by.setdefault(c, []).append(f'M{x0*n} {y*n}h{(x-x0)*n}v{n}h{-(x-x0)*n}z')
    return '', '<g shape-rendering="crispEdges">' + ''.join(f'<path fill="#{c[0]:02x}{c[1]:02x}{c[2]:02x}" d="{"".join(d)}"/>' for c, d in by.items()) + '</g>'

def w17_circuit():
    R = random.Random(17); cx, cy, S = 1040, 540, 230
    o = grad('g', [(0, '#0c2b2a'), (1, '#071a20')], 1, 1) + rgrad('h', [(0, '#3fd0a0', .3), (1, '#3fd0a0', 0)]) + grad('c', [(0, '#24584f'), (1, '#163a38')], 1, 1)
    b = rect('url(#g)') + f'<circle cx="{cx}" cy="{cy}" r="640" fill="url(#h)"/>'
    b += '<g fill="#1a4a45">' + ''.join(f'<circle cx="{x}" cy="{y}" r="2.5"/>' for x in range(20, W, 40) for y in range(20, H, 40)) + '</g>'
    dim, hot, dots = '', '', ''
    n = 11
    for side in range(4):
        for i in range(n):
            u = (i - (n - 1) / 2); off = u * 36
            # เดินเส้น: ออกจากขา -> เฉียง 45 องศากางออก -> ตรง
            a = 50 + (abs(u)) * 10 if abs(u) else 60; dg = u * 26 if side % 2 else u * 34
            far = (cx - S, H - cy - S, cx - S, cy - S)[side] if side != 0 else W - cx - S
            L = R.uniform(.5, 1.05) * far if i % 2 else far + 60
            L = max(L, a + abs(dg) + 30); P = [(S, off), (S + a, off), (S + a + abs(dg), off + dg), (S + L, off + dg)]
            T = [(cx + p, cy + q) if side == 0 else (cx - q, cy + p) if side == 1 else (cx - p, cy - q) if side == 2 else (cx + q, cy - p) for p, q in P]
            d = 'M' + 'L'.join(f'{r1(p)} {r1(q)}' for p, q in T)
            if (i + side) % 4 == 1: hot += d
            else: dim += d
            if i % 2: ex, ey = T[-1]; dots += f'<circle cx="{r1(ex)}" cy="{r1(ey)}" r="13" fill="#0b2426" stroke="{"#f0b45c" if (i+side)%4==1 else "#3f9c84"}" stroke-width="6"/>'
            px, py = T[0]; b += f'<rect x="{r1(px-16)}" y="{r1(py-10)}" width="32" height="20" rx="4" fill="#d9c08a"/>' if side in (0, 2) else f'<rect x="{r1(px-10)}" y="{r1(py-16)}" width="20" height="32" rx="4" fill="#d9c08a"/>'
    b += f'<path d="{dim}" stroke="#2c7a69" stroke-width="7" fill="none" stroke-linejoin="round"/><path d="{hot}" stroke="#f0b45c" stroke-opacity=".22" stroke-width="20" fill="none"/><path d="{hot}" stroke="#f0b45c" stroke-width="7" fill="none" stroke-linejoin="round"/>' + dots
    b += f'<rect x="{cx-S}" y="{cy-S}" width="{2*S}" height="{2*S}" rx="34" fill="url(#c)" stroke="#8aa653" stroke-width="7"/><rect x="{cx-S+24}" y="{cy-S+24}" width="{2*S-48}" height="{2*S-48}" rx="20" fill="none" stroke="#8aa653" stroke-opacity=".35" stroke-width="3"/><circle cx="{cx-S+52}" cy="{cy+S-52}" r="11" fill="#f0b45c"/>'
    return o, b + place(bird(dict(beak='#f0b45c')), cx, cy + 142, 1.3)

def w18_lowpoly():
    R = random.Random(18); D = grad('g', [(0, '#17324f'), (.55, '#3f7f8c'), (1, '#e8b06a')])
    sc = rect('url(#g)') + '<circle cx="1330" cy="330" r="210" fill="#f6cf86"/>' + '<path d="M0 860L260 700L470 820L760 660L1010 800L1330 640L1600 790L1920 680V1080H0Z" fill="#2d5f63"/><path d="M0 980L380 850L800 940L1300 830L1920 930V1080H0Z" fill="#1c4249"/>' + '<path d="M560 902C900 850 1300 880 1960 800" stroke="#5a3b2a" stroke-width="34" fill="none"/>'
    sc += place(bird().replace('stroke-width="6"', 'stroke-width="9"'), 1000, 868, 2.7); px = raster(sc, W, H, defs=D)
    pts = []; cell = {}
    def add(x, y, m):
        c = 60; gx, gy = int(x // c), int(y // c); 
        for i in range(-1, 2):
            for j in range(-1, 2):
                for a, b_ in cell.get((gx + i, gy + j), ()):
                    if (a - x) ** 2 + (b_ - y) ** 2 < m * m: return
        cell.setdefault((gx, gy), []).append((x, y)); pts.append((x + R.uniform(-.01, .01), y + R.uniform(-.01, .01)))
    df = lambda p, q: sum(abs(a - b_) for a, b_ in zip(p, q))
    E = [(x, y) for y in range(4, H - 4, 3) for x in range(4, W - 4, 3) if max(df(px(x - 2, y), px(x + 2, y)), df(px(x, y - 2), px(x, y + 2))) > 70]
    R.shuffle(E)
    for x in range(-20, W + 61, 98): add(x, -20, 5); add(x, H + 20, 5)
    for y in range(60, H, 90): add(-20, y, 5); add(W + 20, y, 5)
    for x, y in E: add(x, y, 9 if 1080 < x < 1420 and 420 < y < 640 else 17)
    for _ in range(9000): 
        x, y = R.uniform(0, W), R.uniform(0, H); add(x, y, 58)
    # สามเหลี่ยม Delaunay (Bowyer-Watson)
    pts.sort(); P = pts + [(-9999, -9999), (9999 * 2, -9999), (960, 99999)]; m = len(pts); act, done = [], []
    def circ(a, b_, c):
        (ax, ay), (bx, by), (qx, qy) = P[a], P[b_], P[c]; d = 2 * (ax * (by - qy) + bx * (qy - ay) + qx * (ay - by)) or 1e-9
        A, B_, C = ax*ax + ay*ay, bx*bx + by*by, qx*qx + qy*qy
        ux, uy = (A * (by - qy) + B_ * (qy - ay) + C * (ay - by)) / d, (A * (qx - bx) + B_ * (ax - qx) + C * (bx - ax)) / d
        return a, b_, c, ux, uy, (ax - ux) ** 2 + (ay - uy) ** 2
    act = [circ(m, m + 1, m + 2)]
    for i in range(m):
        x, y = P[i]; ed = {}; keep = []
        for t in act:
            dx = x - t[3]
            if dx > 0 and dx * dx > t[5]: done.append(t)
            elif dx * dx + (y - t[4]) ** 2 < t[5]:
                for e in ((t[0], t[1]), (t[1], t[2]), (t[0], t[2])): e = tuple(sorted(e)); ed[e] = ed.get(e, 0) + 1
            else: keep.append(t)
        act = keep + [circ(a, b_, i) for (a, b_), c in ed.items() if c == 1]
    out = ''
    for t in done + act:
        if max(t[:3]) >= m: continue
        T = [P[k] for k in t[:3]]; gx, gy = sum(p[0] for p in T) / 3, sum(p[1] for p in T) / 3
        S = [px(min(W-1, max(0, int(gx + (p[0]-gx)*f))), min(H-1, max(0, int(gy + (p[1]-gy)*f)))) for p in T for f in (0, .45)]
        S.sort(key=sum); c = S[len(S) // 2]; k = 1 + R.uniform(-.11, .11) + .05 * math.sin(gx / 90)
        c = '#' + ''.join(f'{int(min(255, max(0, v * k))):02x}' for v in c)
        out += f'<path d="M' + 'L'.join(f'{r1(p)} {r1(q)}' for p, q in T) + f'Z" fill="{c}" stroke="{c}"/>'
    out += '<circle cx="1151" cy="484" r="21" fill="#22262a"/><circle cx="1159" cy="476" r="7" fill="#fff"/>'
    return '', f'<g stroke-width="1.2" stroke-linejoin="round">{out}</g>'

def w19_desk():
    R = random.Random(19)
    o = grad('g', [(0, '#141a3a'), (1, '#4a3a6b')]) + rgrad('l', [(0, '#ffd58a', .6), (1, '#ffd58a', 0)]) + grad('t', [(0, '#8a5638'), (1, '#5b3626')]) + grad('sc', [(0, '#24584f'), (1, '#173f3c')], 1, 1)
    b = rect('#2b2342') + '<rect x="330" y="70" width="1260" height="640" rx="14" fill="#6d4a3c"/><rect x="356" y="96" width="1208" height="588" fill="url(#g)"/><clipPath id="k"><rect x="356" y="96" width="1208" height="588"/></clipPath><g clip-path="url(#k)">'
    x = 356
    while x < 1564:
        w, h = R.choice([80, 100, 130]), R.uniform(150, 390); b += f'<rect x="{x}" y="{684-h:.0f}" width="{w}" height="{h:.0f}" fill="{R.choice(["#1f2146","#272852","#1a1c3d"])}"/>'
        for i in range(int(w // 26)):
            for j in range(int(h // 36)):
                if R.random() < .42: b += f'<rect x="{x+9+i*25}" y="{684-h+16+j*36:.0f}" width="12" height="17" fill="{R.choice(["#ffd27a","#ffb45c","#9fd0e8"])}" opacity="{R.uniform(.45,.95):.2f}"/>'
        x += w
    for i in range(130): x, y = R.uniform(356, 1564), R.uniform(90, 684); b += f'<path d="M{x:.0f} {y:.0f}l-7 {R.uniform(20,44):.0f}" stroke="#cfe0f5" stroke-width="2.6" opacity="{R.uniform(.15,.5):.2f}"/>'
    b += '</g><path d="M960 96V684M356 380H1564" stroke="#6d4a3c" stroke-width="18"/><rect x="300" y="700" width="1320" height="34" rx="8" fill="#7d5747"/>'
    b += '<circle cx="1480" cy="560" r="430" fill="url(#l)"/>' + f'<rect y="830" width="{W}" height="250" fill="url(#t)"/><path d="M0 832H{W}" stroke="#a86f4a" stroke-width="7"/><path d="M0 930H700M860 960H1920M200 1020H1300" stroke="#4b2c20" stroke-opacity=".4" stroke-width="4"/>'
    b += '<path d="M1560 880V560L1440 430" stroke="#d9a441" stroke-width="15" fill="none" stroke-linejoin="round" stroke-linecap="round"/><ellipse cx="1560" cy="884" rx="88" ry="17" fill="#b67a26"/><path d="M1475 385L1345 490Q1430 545 1520 440Z" fill="#e3b04b"/><circle cx="1428" cy="482" r="25" fill="#fff3c9"/>'
    b += '<path d="M420 762H530L514 882H436Z" fill="#d06a3c"/><rect x="410" y="750" width="130" height="24" rx="6" fill="#e27a3f"/>' + ''.join(leaf(475, 754, a, s, c) for a, s, c in ((-140, .8, '#3f7a55'), (-40, .8, '#3f7a55'), (-115, .95, '#5a9a5c'), (-65, .95, '#4d8c5e'), (-90, 1.05, '#6aa552')))
    b += '<path d="M700 596H1080Q1098 596 1098 614V850H682V614Q682 596 700 596Z" fill="#c9cede"/><rect x="700" y="614" width="380" height="220" fill="url(#sc)"/>'
    for i, (a, c) in enumerate(((150, '#e9b949'), (240, '#f4efdf'), (190, '#8aa653'), (270, '#f4efdf'), (120, '#e27a3f'), (210, '#f4efdf'))): b += f'<rect x="{724+(i%3)*18}" y="{638+i*30}" width="{a}" height="11" rx="5" fill="{c}" opacity=".85"/>'
    b += '<path d="M650 850H1130L1160 892H620Z" fill="#e3e6f0"/><path d="M620 892H1160V902Q1160 908 1150 908H630Q620 908 620 902Z" fill="#a9afc4"/><path d="M690 862H1090M682 873H1100" stroke="#8f96b0" stroke-width="6" stroke-dasharray="20 7"/>'
    b += '<path d="M1395 850H1475V900Q1475 930 1435 930Q1395 930 1395 900Z" fill="#f4efdf"/><path d="M1475 862Q1510 862 1506 886Q1502 908 1472 904" stroke="#f4efdf" stroke-width="11" fill="none"/><ellipse cx="1435" cy="851" rx="40" ry="9" fill="#5b3626"/><path d="M1420 825q-16 -24 0 -46t0 -44M1448 825q-16 -24 0 -46t0 -44" stroke="#fff" stroke-opacity=".5" stroke-width="7" fill="none" stroke-linecap="round"/>'
    hp = '<path d="M196 92 C190 24 250 18 260 60" stroke="#22262a" stroke-width="10" fill="none"/><rect x="184" y="78" width="28" height="42" rx="13" fill="#e9b949"/><rect x="190" y="86" width="16" height="26" rx="8" fill="#22262a"/>'
    return o, b + '<ellipse cx="1262" cy="930" rx="100" ry="13" fill="#3a2118" opacity=".5"/>' + place(bird() + hp, 1255, 930, 1.35, flip=True)

def w20_mist():
    R = random.Random(20); o = grad('g', [(0, '#0e2529'), (.7, '#2c5a5c'), (1, '#4f8480')]) + rgrad('m', [(0, '#fff', .16), (1, '#fff', 0)])
    b = rect('url(#g)') + '<circle cx="640" cy="330" r="300" fill="url(#m)"/><circle cx="640" cy="330" r="74" fill="#e4eee6" opacity=".9"/>'
    for i, (y, c0, c1) in enumerate(((560, '#3b6b6b', '#4f8480'), (670, '#2c5759', '#457a77'), (780, '#1f4447', '#366665'), (890, '#143236', '#244e50'), (1000, '#0b2024', '#0f2a2e'))):
        pts = [(x, y + 62 * math.sin(x / (250 - i * 18) + i * 2.1) + 24 * math.sin(x / 71 + i) + 8 * math.sin(x / 23 + i * 3)) for x in range(-20, W + 41, 20)]
        o += grad(f'm{i}', [(0, c0), (1, c1)]); b += f'<path d="M-20 {H}L' + ' '.join(f'{x} {r1(v)}' for x, v in pts) + f'V{H}Z" fill="url(#m{i})"/>'
        if i > 1:
            for x, v in pts:
                if R.random() < .62:
                    h = R.uniform(24, 52) * (i - 1) * .75; w = h * .24; b += f'<path d="M{x} {v-h:.0f}L{x+w:.0f} {v+8:.0f}H{x-w:.0f}Z" fill="{c0}"/>'
    b += '<path d="M1960 590C1800 640 1640 610 1480 640C1410 652 1360 640 1310 655" stroke="#081a1d" stroke-width="13" fill="none" stroke-linecap="round"/>'
    for a in ((1318, 653, 165, .34), (1370, 646, -125, .3), (1600, 622, 60, .4), (1660, 622, -60, .38), (1760, 622, 110, .42), (1840, 616, -70, .44)): b += leaf(*a, '#0d2a2c', vo=.08)
    return o, b + place(bird(dict(beak='#0b1a1c')), 1480, 636, .62, flip=True)

ALL = [('11-thai-lacquer', w11_lacquer), ('12-thai-prajamyam', w12_prajamyam), ('13-thai-canal', w13_canal), ('14-ratchaphruek', w14_ratchaphruek), ('15-space', w15_space),
       ('16-pixel', w16_pixel), ('17-circuit', w17_circuit), ('18-low-poly', w18_lowpoly), ('19-night-desk', w19_desk), ('20-mist', w20_mist)]
