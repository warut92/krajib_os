#!/usr/bin/env python3
"""สร้างภาพของ Krajib OS: python3 art/make.py <โฟลเดอร์ฟอนต์ Loma> <ไฟล์ xkb symbols/th> (ต้องมี Pillow และ inkscape)"""
import re, subprocess, sys, tempfile, os
from PIL import Image, ImageDraw, ImageFont
fonts, xkb = sys.argv[1:3]
A = 'live/config/includes.chroot_after_packages'; B = A + '/etc/calamares/branding/krajib'

BIRD = '''<g stroke-linecap="round" stroke-linejoin="round">
<path d="M118 118 L40 28 L58 22 L146 96 Z" fill="#5d7a3a"/><path d="M58 22 L74 20 L156 92 L140 100 Z" fill="#7c9a4b"/>
<path d="M168 186 l-8 34 m-12 4 l12 -4 l14 5 M200 188 l2 33 m-13 4 l13 -4 l13 5" stroke="#b9773f" stroke-width="6" fill="none"/>
<ellipse cx="178" cy="134" rx="72" ry="60" fill="#f4efdf"/>
<path d="M106 128 C104 74 160 54 206 78 C222 92 214 128 176 146 C146 160 112 160 106 128 Z" fill="#8aa653"/>
<path d="M112 122 C132 108 172 110 184 126 C168 152 126 156 112 122 Z" fill="#5d7a3a"/>
<circle cx="222" cy="86" r="42" fill="#f4efdf"/><path d="M181 80 C184 36 246 30 262 74 C240 66 214 82 181 92 Z" fill="#c8602d"/>
<path d="M260 80 L312 88 L261 97 Z" fill="#4a3b32"/><circle cx="236" cy="84" r="8" fill="#22262a"/><circle cx="239" cy="81" r="2.6" fill="#fff"/></g>'''
def svg(w, h, body): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>\n'
def leaf(x, y, r, s, c): return f'<path transform="translate({x} {y}) rotate({r}) scale({s})" d="M0 0 C40 -60 150 -70 230 0 C150 50 50 50 0 0 Z M0 0 L225 0" fill="{c}" stroke="#ffffff" stroke-opacity=".10" stroke-width="3"/>'
wall = svg(1920, 1080, '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1f4a43"/><stop offset="1" stop-color="#0f2a2c"/></linearGradient></defs>'
  '<rect width="1920" height="1080" fill="url(#g)"/><path d="M700 820 C1050 760 1450 790 1960 640" stroke="#6b4a33" stroke-width="20" fill="none" stroke-linecap="round"/>'
  + leaf(880,792,-60,1,'#3f7a55') + leaf(1010,782,40,.8,'#2f6448') + leaf(1560,758,-40,1.1,'#3f7a55') + leaf(1700,728,35,1,'#2f6448') + leaf(1790,700,-65,.8,'#4d8c5e') + leaf(705,820,170,.7,'#4d8c5e')
  + f'<g transform="translate(1080 330) scale(2)">{BIRD}</g>')
open(A+'/usr/share/backgrounds/krajib/krajib.svg','w').write(wall)
icon = svg(256, 256, f'<rect width="256" height="256" rx="56" fill="#1f4a43"/><g transform="translate(8 34) scale(.76)">{BIRD}</g>')
open(A+'/usr/share/icons/hicolor/scalable/apps/krajib.svg','w').write(icon)

def png(text, w, h, out):
    with tempfile.NamedTemporaryFile('w', suffix='.svg', delete=False) as f: f.write(text)
    subprocess.run(['inkscape', f.name, '-w', str(w), '-h', str(h), '-o', out], check=True, stderr=subprocess.DEVNULL); os.unlink(f.name)
png(icon, 256, 256, B+'/logo.png')
png(svg(640, 260, f'<g transform="translate(160 5)">{BIRD}</g>'), 640, 260, B+'/welcome.png')

F = lambda s, b='': ImageFont.truetype(f'{fonts}/Loma{b}.otf', s)
im = Image.new('RGB', (760, 420), '#1f4a43'); d = ImageDraw.Draw(im); lo = Image.open(B+'/welcome.png').resize((443, 180)); im.paste(lo, (158, 30), lo)
d.text((380, 245), 'กำลังติดตั้งนกกระจิบ', font=F(34,'-Bold'), fill='#fff', anchor='mm')
for i, t in enumerate(['สลับภาษาไทย/อังกฤษด้วยปุ่ม ~ หรือ Win+Space', 'เปลี่ยนแป้นเกษมณี/มนูญชัยได้จากเมนู "แป้นพิมพ์ไทย"', 'ใช้งานเครื่องต่อได้ระหว่างรอ']):
    d.text((380, 305+i*36), t, font=F(20), fill='#dfe9d8', anchor='mm')
im.save(B+'/slide.png')

names = dict(zip('kokai khokhai khokhuat khokhwai khokhon khorakhang ngongu chochan choching chochang soso chochoe yoying dochada topatak thothan thonangmontho thophuthao nonen dodek totao thothung thothahan thothong nonu bobaimai popla phophung fofa phophan fofan phosamphao moma yoyak rorua ru loling lu wowaen sosala sorusi sosua hohip lochula oang honokhuk paiyannoi saraa maihanakat saraaa saraam sarai saraii saraue sarauee sarau sarauu phinthu'.split(), range(0xe01, 0xe3b)))
names.update(zip('baht sarae saraae sarao saraaimaimuan saraaimaimalai lakkhangyao maiyamok maitaikhu maiek maitho maitri maichattawa thanthakhat nikhahit'.split(), range(0xe3f, 0xe4e)))
names.update({'lek'+n: 0xe50+i for i, n in enumerate('sun nung song sam si ha hok chet paet kao'.split())})
other = dict(underscore='_', percent='%', slash='/', minus='-', plus='+', equal='=', quotedbl='"', comma=',', period='.', parenleft='(', parenright=')', question='?', exclam='!', at='@', numbersign='#', dollar='$', asciicircum='^', ampersand='&', asterisk='*', grave='`', asciitilde='~')
def ch(k):
    if k.startswith('Thai_'): c = chr(names[k[5:]])
    else: c = other.get(k, k)
    return '◌'+c if '\u0e34' <= c <= '\u0e3a' or c == '\u0e31' or '\u0e47' <= c <= '\u0e4e' else c
def layout(variant):
    s = re.search(r'xkb_symbols "%s" \{(.*?)\n\};' % variant, open(xkb).read(), re.S).group(1)
    return {k: [ch(x.strip()) for x in v.split(',')[:2]] for k, v in re.findall(r'key <(\w+)>\s*\{\[([^\]]*)\]', s)}
for v, title in (('basic', 'เกษมณี'), ('mnc', 'มนูญชัย')):
    L = layout(v); im = Image.new('RGB', (760, 262), '#f7f7f2'); d = ImageDraw.Draw(im)
    d.text((12, 6), 'แป้น'+title, font=F(20,'-Bold'), fill='#1f4a43')
    for r, (p, n, x0) in enumerate((('AE',12,54), ('AD',12,78), ('AC',11,90), ('AB',10,114))):
        for i in range(n):
            x, y = x0+i*50, 40+r*54; d.rounded_rectangle((x, y, x+46, y+50), 6, fill='#fff', outline='#9fb0a4')
            lo_, up = L[f'{p}{i+1:02d}']
            d.text((x+15, y+34), lo_, font=F(20,'-Bold'), fill='#1f4a43', anchor='mm'); d.text((x+34, y+14), up, font=F(14), fill='#b4552a', anchor='mm')
    im.save(f'{B}/keyboard-{v}.png')
