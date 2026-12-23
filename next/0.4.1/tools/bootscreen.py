#!/usr/bin/env python3
"""สร้างภาพของเมนูเปิดเครื่อง (GRUB) และหน้าโหลด (Plymouth): bootscreen.py โฟลเดอร์ next/0.4.1"""
import os, re, subprocess, sys
import cairo
from wallpapers import Rsvg, bird, grad, leaf, place, r1, text

N = sys.argv[1]; FONTS = f'{N}/../../live/config/includes.chroot_after_packages/usr/share/fonts/truetype/lomaputta'
GRUB, PLY = f'{N}/usr/share/grub/themes/krajib', f'{N}/usr/share/plymouth/themes/krajib'
CREAM, ORANGE, GREEN, DARK = '#f4efdf', '#e27a3f', '#8aa653', '#5d7a3a'
TOP, BOT = '#24584f', '#0f2a2c'

def png(path, w, h, body, defs='', scale=1, opaque=False):
    W, H = round(w * scale), round(h * scale)
    sf = cairo.ImageSurface(cairo.FORMAT_RGB24 if opaque else cairo.FORMAT_ARGB32, W, H); r = Rsvg.Rectangle(); r.width, r.height = W, H
    Rsvg.Handle.new_from_data(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs>{defs}</defs>{body}</svg>'.encode()).render_document(cairo.Context(sf), r)
    os.makedirs(os.path.dirname(path), exist_ok=True); sf.write_to_png(path)

def word(s, size, color, font='Noto Looped Thai Bold'):
    d, x, y, w, h, b = text(s, font, size)
    return f'<path transform="translate({r1(-x)} {r1(-b)})" d="{d}" fill="{color}"/>', w

# ---------- โลโก้ (หน่วยของจอ 1920x1080) : กรอบ 1000x250 ฐานตัวหนังสืออยู่ที่ y=225 ----------
LW, LH, BASE_Y = 1000, 250, 225
a, wa = word('กระจิบ', 200, CREAM); o, wo = word('OS', 200, ORANGE, 'Noto Sans Bold')
x0 = (LW - wa - 45 - wo) / 2; xo = x0 + wa + 45
logo = f'<g transform="translate({r1(x0)} {BASE_Y})">{a}</g><g transform="translate({r1(xo)} {BASE_Y})">{o}</g>'
_, _, oy, _, _, ob = text('OS', 'Noto Sans Bold', 200); O_TOP = BASE_Y - ob + oy     # ขอบบนของตัว O
png(f'{PLY}/logo.png', LW, LH, logo)
c = dict(beak='#e9b949'); BW, BH, BS = 330, 230, 1     # นกหันขวา เท้าอยู่ที่ (165, 228)
png(f'{PLY}/bird.png', BW, BH, place(bird(c), 165, 226, BS)); png(f'{PLY}/blink.png', BW, BH, place(bird(c, sleep=True).replace('M244 104 L262 99 L259 134 Z', 'M260 80 L312 88 L261 97 Z'), 165, 226, BS))
BX, BY = xo + 72 - 165, O_TOP + 4 - 226                # มุมซ้ายบนของภาพนก เทียบกับมุมโลโก้

# ---------- เถาใบไม้ 8 ใบ แทนแถบโหลด ----------
VW, VH, Y = 760, 130, 65
P = ((10, Y), (260, Y - 34), (500, Y + 34), (750, Y - 6))
def pt(t): u = 1 - t; return [u**3*P[0][k] + 3*u*u*t*P[1][k] + 3*u*t*t*P[2][k] + t**3*P[3][k] for k in (0, 1)]
def vine(n, stem, up, dn):
    end = n / 8; s = 'M' + 'L'.join(f'{r1(p[0])} {r1(p[1])}' for p in (pt(end * i / 60) for i in range(61)))
    b = f'<path d="{s}" stroke="{stem}" stroke-width="7" fill="none" stroke-linecap="round"/>' if n else ''
    for i in range(n): b += leaf(*pt((i + .62) / 8), -42 if i % 2 == 0 else 38, .24, dn if i % 2 else up)
    return b
png(f'{PLY}/vine-base.png', VW, VH, f'<g opacity=".16">{vine(8, "#fff", "#fff", "#fff")}</g>')
for i in range(1, 9): png(f'{PLY}/vine-{i}.png', VW, VH, vine(i, GREEN, '#a5c26a', '#7c9a4b'))
png(f'{PLY}/leaf.png', 44, 30, leaf(3, 15, 0, .165, '#a5c26a'))
for name, s in (('boot', 'กำลังเปิดเครื่อง'), ('off', 'กำลังปิดเครื่อง'), ('reboot', 'กำลังเริ่มใหม่'), ('password', 'พิมพ์รหัสผ่านเพื่อปลดล็อกดิสก์ แล้วกด Enter')):
    t, w = word(s, 36, CREAM, 'Lomaputta Bold'); png(f'{PLY}/t-{name}.png', round(w) + 8, 64, f'<g transform="translate(4 44)" opacity=".85">{t}</g>')

# ---------- Plymouth ----------
rgb = lambda h: ', '.join(f'{int(h[i:i+2], 16) / 255:.3f}' for i in (1, 3, 5))
LOGO_Y = 240          # ขอบบนโลโก้บนจอสูง 1080
open(f'{PLY}/krajib.plymouth', 'w').write('''[Plymouth Theme]
Name=Krajib
Description=นกกระจิบ
ModuleName=script

[script]
ImageDir=/usr/share/plymouth/themes/krajib
ScriptFile=/usr/share/plymouth/themes/krajib/krajib.script
''')
open(f'{PLY}/krajib.script', 'w').write(f'''# หน้าโหลดของ Krajib OS: สร้างโดย next/0.4.1/tools/bootscreen.py
Window.SetBackgroundTopColor({rgb(TOP)});
Window.SetBackgroundBottomColor({rgb(BOT)});

w = Window.GetWidth(); h = Window.GetHeight();
k = h / 1080;                               # ย่อขยายตามความสูงจอ แต่ไม่ให้โลโก้ล้นจอแคบ
if (k > w / 1100) k = w / 1100;

fun load(name) {{
    img = Image(name);
    if (k < 0.99 || k > 1.01) img = img.Scale(Math.Int(img.GetWidth() * k), Math.Int(img.GetHeight() * k));
    return img;
}}
fun put(image, x, y, z) {{
    s = Sprite(image); s.SetX(Math.Int(x)); s.SetY(Math.Int(y)); s.SetZ(z);
    return s;
}}

left = w / 2 - {LW // 2} * k; top = h * {LOGO_Y / 1080:.4f};
logo = put(load("logo.png"), left, top, 1);
bird_open = load("bird.png"); bird_shut = load("blink.png");
bird_x = left + {r1(BX)} * k; bird_y = top + {r1(BY)} * k;
bird = put(bird_open, bird_x, bird_y, 2);

vine_x = w / 2 - {VW // 2} * k; vine_y = top + 300 * k;
base = put(load("vine-base.png"), vine_x, vine_y, 1);
for (i = 1; i <= 8; i++) vines[i] = load("vine-" + i + ".png");
vine = put(vines[1], vine_x, vine_y, 2); vine.SetOpacity(0);

mode = Plymouth.GetMode();
name = "t-boot.png";
if (mode == "shutdown") name = "t-off.png";
if (mode == "reboot") name = "t-reboot.png";
text_y = vine_y + 170 * k;
text_image = load(name);
text = put(text_image, w / 2 - text_image.GetWidth() / 2, text_y, 2);

tick = 0;
fun refresh() {{
    global.tick++;
    # ใบไม้งอกทีละใบ ค้างไว้ แล้วจางเพื่อเริ่มใหม่
    c = tick % 260;
    n = Math.Int(c / 20) + 1;
    if (n > 8) n = 8;
    if (n != global.shown) {{ vine.SetImage(vines[n]); global.shown = n; }}
    o = 1;
    if (c < 10 && n == 1) o = c / 10;
    if (c > 225) o = (260 - c) / 35;
    if (global.asking) o = 0;
    vine.SetOpacity(o);
    # นกกระโดดสองที แล้วกะพริบตา
    b = tick % 150;
    y = 0;
    if (b < 32) y = Math.Abs(Math.Sin(b / 16 * 3.14159)) * 16 * k;
    bird.SetY(Math.Int(bird_y - y));
    s = 0;
    if ((b > 80 && b < 87) || (b > 94 && b < 101)) s = 1;
    if (s != global.blinking) {{
        if (s) bird.SetImage(bird_shut); else bird.SetImage(bird_open);
        global.blinking = s;
    }}
}}
shown = 0; blinking = 0; asking = 0;
Plymouth.SetRefreshFunction(refresh);

# ดิสก์เข้ารหัส: ใบไม้หนึ่งใบต่อหนึ่งตัวอักษร
leaf = load("leaf.png");
pass_image = load("t-password.png");
fun password(prompt, count) {{
    global.asking = 1; vine.SetOpacity(0); base.SetOpacity(0);
    text.SetImage(pass_image); text.SetX(Math.Int(w / 2 - pass_image.GetWidth() / 2));
    if (count > 24) count = 24;
    for (i = 0; i < 24; i++) {{
        if (i < count) global.dots[i] = put(leaf, w / 2 + (i - count / 2) * leaf.GetWidth(), vine_y + 40 * k, 3);
        else global.dots[i] = NULL;
    }}
}}
fun normal() {{
    global.asking = 0; base.SetOpacity(1);
    for (i = 0; i < 24; i++) global.dots[i] = NULL;
    text.SetImage(text_image); text.SetX(Math.Int(w / 2 - text_image.GetWidth() / 2));
}}
Plymouth.SetDisplayPasswordFunction(password);
Plymouth.SetDisplayNormalFunction(normal);
''')
os.makedirs(f'{N}/etc/plymouth', exist_ok=True)
open(f'{N}/etc/plymouth/plymouthd.conf', 'w').write('[Daemon]\nTheme=krajib\nShowDelay=0\n')

# ---------- GRUB ----------
s = 720 / 1080; lx = (1920 - LW) / 2
bg = f'<rect width="1920" height="1080" fill="url(#g)"/><g transform="translate({lx} {LOGO_Y})">{logo}<g transform="translate({r1(BX)} {r1(BY)})">{place(bird(c), 165, 226, BS)}</g></g>'
png(f'{GRUB}/background.png', 1920, 1080, bg, grad('g', [(0, TOP), (1, BOT)]), s, True)
R = 10                # มุมมนของแถบที่เลือก แบ่ง 9 ชิ้น
for n, x, y, w, h in (('nw', 0, 0, R, R), ('n', R, 0, 4, R), ('ne', R + 4, 0, R, R), ('w', 0, R, R, 4), ('c', R, R, 4, 4), ('e', R + 4, R, R, 4), ('sw', 0, R + 4, R, R), ('s', R, R + 4, 4, R), ('se', R + 4, R + 4, R, R)):
    png(f'{GRUB}/select_{n}.png', w, h, f'<rect x="{-x}" y="{-y}" width="{2*R+4}" height="{2*R+4}" rx="{R}" fill="{ORANGE}"/>')
names = {}
for size, f in ((24, 'Lomaputta-Bold'), (17, 'Lomaputta')):
    out = f'{GRUB}/{f}-{size}.pf2'
    subprocess.check_call(['grub-mkfont', '-s', str(size), '-r', '0x20-0x7e,0xa0-0xff,0xe00-0xe7f,0x2013-0x2026,0x2190-0x2193,0x25cc-0x25cc,0xf700-0xf71a', '-o', out, f'{FONTS}/{f}.ttf'])
    names[size] = re.search(rb'NAME.{4}([^\0]+)', open(out, 'rb').read(), re.S).group(1).decode()
print(names)
# ข้อความไทยเป็นรูป: เปิด Secure Boot แล้ว GRUB ไม่ยอมโหลดฟอนต์ และฟอนต์ที่มีอยู่วางสระไทยไม่ถูก
MW = 500
for name, t in (('start', 'เริ่มใช้งาน กระจิบ OS'), ('safe', 'โหมดปลอดภัย (ใช้เมื่อภาพไม่ขึ้น)'), ('uefi', 'ตั้งค่า UEFI ของเครื่อง')):
    b, w = word(t, 27, '#ffffff', 'Lomaputta Bold'); png(f'{GRUB}/icons/krajib-{name}.png', MW, 38, f'<g transform="translate({r1(MW / 2 + 44 - w / 2)} 30)">{b}</g>')
b, w = word('กดปุ่มลูกศรขึ้นลงเพื่อเลือก แล้วกด Enter', 19, '#b4c7b8', 'Lomaputta'); HW = round(w) + 4
png(f'{GRUB}/hint.png', HW, 30, f'<g transform="translate(2 21)">{b}</g>')
# หลังเลือกเมนู GRUB เปิดช่องข้อความ (ปกติเป็นกรอบดำ): ให้อยู่ใต้โลโก้และใช้พื้นไล่สีต่อจากฉากหลัง
T = .46; mix = '#' + ''.join(f'{round(int(TOP[i:i+2], 16) * (1 - T) + int(BOT[i:i+2], 16) * T):02x}' for i in (1, 3, 5))
b, w = word('กำลังโหลด กรุณารอสักครู่', 27, CREAM, 'Lomaputta Bold'); LHH = round(720 * (1 - T))
png(f'{GRUB}/loading.png', 1280, LHH, f'<rect width="1280" height="{LHH}" fill="url(#g)"/><g transform="translate({r1(640 - w / 2)} 110)">{b}</g>', grad('g', [(0, mix), (1, BOT)]), 1, True)
for name, icon in (('theme', 0), ('live', MW)):     # theme = เครื่องที่ติดตั้งแล้ว (ชื่อรายการเป็นตัวหนังสือ), live = เมนูของ ISO
    open(f'{GRUB}/{name}.txt', 'w').write(f"""# เมนูเปิดเครื่องของ Krajib OS: สร้างโดย next/0.4.1/tools/bootscreen.py
desktop-image: "background.png"
desktop-image-scale-method: "crop"
desktop-color: "{BOT}"
title-text: ""
terminal-font: "GNU Unifont Regular 16"
terminal-left: "0"
terminal-top: "46%"
terminal-width: "100%"
terminal-height: "54%"
terminal-border: "0"

+ boot_menu {{
    left = 50%-{(MW + 108) // 2}
    width = {MW + 108}
    top = 49%
    height = 40%
    item_font = "{names[24]}"
    selected_item_font = "{names[24]}"
    item_color = "#e4e8d8"
    selected_item_color = "#ffffff"
    selected_item_pixmap_style = "select_*.png"
    item_height = {38 if icon else 28}
    item_padding = 0
    item_spacing = {20 if icon else 26}
    icon_width = {icon}
    icon_height = {38 if icon else 0}
    item_icon_space = 0
    scrollbar = false
}}
+ progress_bar {{
    id = "__timeout__"
    left = 50%-130
    top = 89%
    width = 260
    height = 24
    font = "{names[17]}"
    text = "%d"
    text_color = "#f4efdf"
    fg_color = "#5d7a3a"
    bg_color = "#1b4340"
    border_color = "#1b4340"
}}
+ image {{
    left = 50%-{HW // 2}
    top = 95%
    file = "hint.png"
}}
""")
