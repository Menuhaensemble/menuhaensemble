"""YouTube thumbnails v3 — three directions drawn from 기술_디자인 + the December poster set.
A  Poster series  : poster's condensed caps 'MENUHA IN NEW YORK / SEOUL', cream(NY) / blue #4A6FAE(Seoul) panel + real photo
B  Cinema         : full-bleed warm footage in 2.39:1 band, Noto Serif KR title + gold italic, calm classic
C  Editorial      : full-bleed photo, huge condensed English title, small serif Korean, orange city tag
"""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import *
from cinelib import F
FR = '/tmp/claude-0/s/967157151719/scratchpad/yt/fr/'
OUT = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] not in ('AB', 'AB2', 'C2') else '/home/user/newgate/work/thumbs_v3/'
os.makedirs(OUT, exist_ok=True)
CREAM = (245, 237, 216); BLUE = (74, 111, 174); ORANGE = (228, 87, 46); WHITE = (255, 255, 255)
AN = 'Anton-Regular.ttf'; SR = 'noto-serif-kr-v32-korean_latin-500.ttf'; SR6 = 'noto-serif-kr-v32-korean_latin-600.ttf'
SANS = 'noto-sans-kr-v40-korean_latin-500.ttf'
GRADE = "colortemperature=temperature=5200:mix=0.55,colorbalance=rs=0.02:bs=-0.05:rh=0.02:bh=-0.03,eq=brightness=0.03:contrast=1.06:saturation=1.04:gamma=1.06"
CITY = {'NEW YORK': 'NEW YORK', 'KOREA': 'SEOUL', 'ENSEMBLE MENUHA': None}


def frame(id_, k, w, h, focus=0.5):
    s = Image.open(f'{FR}{id_}_maxres{k}.jpg').convert('RGB')
    g = s.convert('L'); W0, H0 = s.size; px = g.load()
    rows = [sum(px[x, y] for x in range(0, W0, 8)) / (W0 / 8) for y in range(H0)]
    cols = [sum(px[x, y] for y in range(0, H0, 8)) / (H0 / 8) for x in range(W0)]
    y0 = next(y for y in range(H0) if rows[y] > 20) + 4; y1 = H0 - next(y for y in range(H0) if rows[H0 - 1 - y] > 20) - 4
    x0 = next(x for x in range(W0) if cols[x] > 20) + 4; x1 = W0 - next(x for x in range(W0) if cols[W0 - 1 - x] > 20) - 4
    c = s.crop((x0, y0, x1, y1)); cw, ch = c.size; tr = w / h
    if cw / ch > tr:
        nw = int(ch * tr); l = int((cw - nw) * focus); c = c.crop((l, 0, l + nw, ch))
    else:
        nh = int(cw / tr); t = (ch - nh) // 3; c = c.crop((0, t, cw, t + nh))
    p = OUT + '_a.png'; q = OUT + '_b.png'; c.resize((w, h), Image.LANCZOS).save(p)
    subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', GRADE, '-y', q], check=True)
    return Image.open(q).convert('RGBA')


def fit(d, lines, name, maxw, start, minsz=30):
    s = start
    while s > minsz and max(d.textlength(l, font=F(name, s)) for l in lines) > maxw: s -= 2
    return F(name, s)


def tracked(d, xy, text, font, fill, track, anchor='l'):
    x, y = xy
    w = sum(d.textlength(ch, font=font) for ch in text) + track * (len(text) - 1)
    if anchor == 'r': x -= w
    if anchor == 'm': x -= w / 2
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill); x += d.textlength(ch, font=font) + track
    return w


def grad(w, h, a0, a1, p0=0.0, p1=1.0, col=(10, 10, 20), horiz=False, gamma=1.3):
    n = w if horiz else h
    m = Image.new('L', (n, 1) if horiz else (1, n))
    m.putdata([int(255 * (a0 + (a1 - a0) * max(0, min(1, (i / n - p0) / (p1 - p0))) ** gamma)) for i in range(n)])
    m = m.resize((w, h)); im = Image.new('RGBA', (w, h), col + (255,)); im.putalpha(m); return im


# ---------- A: poster series ----------
def A(n, id_, k, title, sub, region, en, focus=0.5):
    city = CITY[region]
    bg = BLUE if city == 'SEOUL' else (CREAM if city else PAPER)
    fg = WHITE if city == 'SEOUL' else INK
    acc = CREAM if city == 'SEOUL' else DAWN
    im = Image.new('RGBA', (1280, 720), bg + (255,))
    im.alpha_composite(frame(id_, k, 700, 720, focus), (580, 0))
    d = ImageDraw.Draw(im)
    head = ['MENUHA', f'IN {city}'] if city else ['ENSEMBLE', 'MENUHA']
    fa = fit(d, head, AN, 460, 96); y = 52
    for l in head:
        d.text((60, y), l, font=fa, fill=fg); y += int(fa.size * 1.08)
    comma(im, 520, 58, 70, fg if city == 'SEOUL' else INK)
    y += 30
    d.line((62, y, 520, y), fill=fg if city == 'SEOUL' else (168, 164, 160), width=4)
    ft = fit(d, title, SR6, 470, 64 if len(title) == 1 else 54, 34); y += 34
    for l in title:
        d.text((60, y), l, font=ft, fill=fg); y += int(ft.size * 1.32)
    d.text((62, y + 8), sub, font=fit(d, [sub], ISI, 470, 36, 22), fill=acc)
    im.convert('RGB').save(f'{OUT}A_{n:02d}.jpg', quality=93)


# ---------- B: cinema 2.39 ----------
def B(n, id_, k, title, sub, region, en, focus=0.5):
    im = Image.new('RGBA', (1280, 720), (12, 12, 22, 255))
    bh = int(1280 / 2.39)  # 536
    top = 52
    im.alpha_composite(frame(id_, k, 1280, bh, focus), (0, top))
    im.alpha_composite(grad(1280, bh, 0, 0.55, 0.55, 1.0), (0, top))  # gentle fall-off into lower bar
    im.alpha_composite(grad(1280, bh, 0.35, 0, 0, 0.35, horiz=True), (0, top))
    d = ImageDraw.Draw(im)
    city = CITY[region]
    lab = 'ENSEMBLE MENUHA' + (f'  ·  {city}' if city else '')
    tracked(d, (60, 16), lab, F(SANS, 17), DAWN2, 5)
    comma(im, 1222, 12, 30, DAWN2)
    ft = fit(d, [' '.join(title)], SR, 1000, 60, 36)
    if ' '.join(title).lower() == en.lower(): en = ''
    yb = 720 - 132 + 14
    d.text((60, yb - 40), ' '.join(title), font=ft, fill=WHITE, anchor='ls')
    d.text((62, yb + 22), en, font=F(ISI, 40), fill=DAWN2, anchor='ls')
    w = d.textlength(en, font=F(ISI, 40)) + (22 if en else 0)
    d.text((62 + w, yb + 14), sub, font=F(SANS, 19), fill=(190, 188, 200), anchor='ls')
    im.convert('RGB').save(f'{OUT}B_{n:02d}.jpg', quality=93)


# ---------- C: editorial big type ----------
def C(n, id_, k, title, sub, region, en, focus=0.5):
    im = frame(id_, k, 1280, 720, focus)
    im.alpha_composite(grad(1280, 720, 0, 0.82, 0.35, 1.0))
    d = ImageDraw.Draw(im)
    words = en.upper().split()
    lines = [en.upper()] if len(en) <= 12 else [' '.join(words[:len(words) // 2 + len(words) % 2]), ' '.join(words[len(words) // 2 + len(words) % 2:])]
    fe = fit(d, lines, AN, 1120, 200 if len(lines) == 1 else 150, 80)
    lh = int(fe.size * 0.98); base = 720 - 92 - lh * (len(lines) - 1)
    for i, l in enumerate(lines):
        d.text((54, base + i * lh), l, font=fe, fill=CREAM, anchor='ls')
    d.text((60, 720 - 38), ' '.join(title) + '   ' + sub, font=fit(d, [' '.join(title) + '   ' + sub], SR, 1100, 30, 20), fill=WHITE, anchor='ls')
    city = CITY[region] or 'MENUHA'
    f = F(AN, 30); w = d.textlength(city, font=f) + 36
    d.rectangle((54, 46, 54 + w, 46 + 52), fill=ORANGE); d.text((54 + 18, 46 + 26), city, font=f, fill=WHITE, anchor='lm')
    comma(im, 1218, 40, 54, CREAM)
    im.convert('RGB').save(f'{OUT}C_{n:02d}.jpg', quality=93)



# ---------- AB: poster series x cinema (A layout, B typography + film look, city line drawing) ----------
from skyline import ny, seoul
SAND = (203, 181, 148)
def AB(n, id_, k, title, sub, region, en, focus=0.5):
    city = CITY[region]
    kr = city == 'SEOUL'
    bg = BLUE if kr else (CREAM if city else PAPER)
    fg = WHITE if kr else INK
    im = Image.new('RGBA', (1280, 720), bg + (255,))
    # photo: cinema treatment (warm grade, vignette, letterbox bars, gold hairline)
    PW = 690; ph = frame(id_, k, PW, 720, focus)
    vg = Image.new('L', (PW, 720), 0); dv = ImageDraw.Draw(vg)
    for i in range(60): dv.rectangle((i * 2, i * 2, PW - i * 2, 720 - i * 2), outline=int(150 * (1 - i / 60) ** 2))
    vgi = Image.new('RGBA', (PW, 720), (8, 8, 16, 255)); vgi.putalpha(vg); ph.alpha_composite(vgi)
    im.alpha_composite(ph, (1280 - PW, 0))
    d = ImageDraw.Draw(im)
    bar = 34
    d.rectangle((1280 - PW, 0, 1280, bar), fill=(12, 12, 22)); d.rectangle((1280 - PW, 720 - bar, 1280, 720), fill=(12, 12, 22))
    tracked(d, (1280 - PW + 22, 10), 'ENSEMBLE MENUHA', F(SANS, 13), DAWN2, 4)
    tracked(d, (1280 - 22, 720 - bar + 10), (city or 'NEW YORK · SEOUL'), F(SANS, 13), DAWN2, 4, anchor='r')
    PX = 1280 - PW
    # Seoul: sand moon cut by panel corner with comma inside (Korean poster language)
    if kr:
        mo = Image.new('RGBA', (1280, 720), (0, 0, 0, 0)); ImageDraw.Draw(mo).ellipse((PX - 150, -95, PX + 45, 100), fill=SAND + (255,))
        mo.paste((0, 0, 0, 0), (PX, 0, 1280, 720)); im.alpha_composite(mo); d = ImageDraw.Draw(im)
        comma(im, PX - 62, 16, 50, BLUE)
    else:
        comma(im, PX - 58, 50, 54, INK)
    head = ['MENUHA', f'IN {city}'] if city else ['ENSEMBLE', 'MENUHA']
    fa = fit(d, head, AN, PX - 170, 80); y = 44
    for l in head:
        d.text((52, y), l, font=fa, fill=fg); y += int(fa.size * 1.06)
    y += 22
    ft = fit(d, title, SR6, PX - 100, 56 if len(title) == 1 else 46, 30)
    for l in title:
        d.text((52, y), l, font=ft, fill=fg); y += int(ft.size * 1.34)
    if en and ' '.join(title).lower() != en.lower():
        d.text((54, y + 2), en, font=fit(d, [en], ISI, PX - 100, 38, 24), fill=SAND if kr else DAWN); y += 46
    d.text((54, y + 6), sub, font=fit(d, [sub], SANS, PX - 100, 19, 14), fill=(222, 228, 240) if kr else MUTE)
    # city line drawing along the bottom of the panel
    if kr: seoul(im, 30, 704, PX - 60, (236, 240, 248, 235), (240, 205, 120, 255))
    elif city: ny(im, 30, 704, PX - 60, INK + (200,), DAWN + (255,))
    else:
        ny(im, 24, 704, (PX - 60) // 2, INK + (200,), DAWN + (255,)); seoul(im, 24 + (PX - 48) // 2, 704, (PX - 60) // 2, INK + (200,), DAWN + (255,))
    im.convert('RGB').save(f'{OUT}AB_{n:02d}.jpg', quality=93)


# ---------- AB2: one image — full-bleed photo, performer centred in the open area, panel colour melts into the photo ----------
from subject import find
FOCUS = {  # manual overrides (checked by eye): n -> (cx, cy, face_h) in source px; duos/groups use the group centre
    10: (552, 381, 46), 2: (880, 200, 100), 8: (853, 370, 60), 14: (960, 250, 150), 15: (320, 410, 70), 17: (640, 330, 130),
    18: (400, 340, 55), 20: (740, 440, 50), 21: (800, 430, 60), 23: (820, 470, 50), 25: (600, 300, 140), 28: (535, 350, 45)}
def frame_subject(n, id_, k, tx=900, ty=300):
    path = f'{FR}{id_}_maxres{k}.jpg'
    s = Image.open(path).convert('RGB'); W0, H0 = s.size
    g = s.convert('L'); px = g.load()
    rows = [sum(px[x, y] for x in range(0, W0, 8)) / (W0 / 8) for y in range(H0)]
    cols = [sum(px[x, y] for y in range(0, H0, 8)) / (H0 / 8) for x in range(W0)]
    y0 = next(y for y in range(H0) if rows[y] > 20) + 4; y1 = H0 - next(y for y in range(H0) if rows[H0 - 1 - y] > 20) - 4
    x0 = next(x for x in range(W0) if cols[x] > 20) + 4; x1 = W0 - next(x for x in range(W0) if cols[W0 - 1 - x] > 20) - 4
    f = FOCUS.get(n) or find(path, (x0, y0, x1, y1))
    cw, ch = x1 - x0, y1 - y0
    if f: fx, fy, fh = f[0] - x0, f[1] - y0, f[2]
    else: fx, fy, fh = cw * 0.6, ch * 0.4, ch * 0.08
    # scale: cover the frame, give the face ~95px, keep the face reachable at (tx,ty)
    sc = max(1280 / cw, 720 / ch, min(95 / fh, 1.9))
    sc = max(sc, min(2.4, tx / max(1, fx)), min(2.4, (1280 - tx) / max(1, cw - fx)))
    ox = tx - fx * sc; oy = ty - fy * sc
    ox = min(0, max(1280 - cw * sc, ox)); oy = min(0, max(720 - ch * sc, oy))
    c = s.crop((x0, y0, x1, y1)).resize((int(cw * sc), int(ch * sc)), Image.LANCZOS)
    out = Image.new('RGB', (1280, 720)); out.paste(c, (int(ox), int(oy)))
    p = OUT + '_a.png'; q = OUT + '_b.png'; out.save(p)
    subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', PAL['grade'] + (f",noise=alls={PAL['grain']}:allf=t" if PAL['grain'] else ''), '-y', q], check=True)
    return Image.open(q).convert('RGBA'), (fx * sc + ox, fy * sc + oy, fh * sc)

# colour palettes: base = approved AB2 look; Y1-Y3 = younger options
PALS = {
 'base': dict(cream=CREAM, blue=BLUE, ivory=PAPER, acc=DAWN, acc_kr=SAND, gold_kr=(240, 205, 120), grade=GRADE, grain=5, tint=34, vig=110, tag=''),
 'Y1': dict(cream=(251, 247, 238), blue=(62, 112, 204), ivory=(252, 252, 250), acc=DAWN, acc_kr=SAND, gold_kr=(240, 205, 120),
            grade="colortemperature=temperature=6200:mix=0.3,eq=brightness=0.05:contrast=1.08:saturation=1.14:gamma=1.10", grain=3, tint=16, vig=45, tag='Y1'),
 'Y2': dict(cream=(251, 247, 238), blue=(62, 112, 204), ivory=(252, 252, 250), acc=ORANGE, acc_kr=(255, 178, 140), gold_kr=(255, 160, 110),
            grade="colortemperature=temperature=6200:mix=0.3,eq=brightness=0.05:contrast=1.08:saturation=1.14:gamma=1.10", grain=3, tint=16, vig=45, tag='Y2'),
 'Y3': dict(cream=(255, 236, 220), blue=(45, 94, 222), ivory=(255, 244, 236), acc=ORANGE, acc_kr=(255, 196, 150), gold_kr=(255, 170, 110),
            grade="colortemperature=temperature=6000:mix=0.3,eq=brightness=0.04:contrast=1.12:saturation=1.22:gamma=1.06", grain=0, tint=20, vig=0, tag='Y3'),
}
PAL = dict(PALS['base'])

def AB2(n, id_, k, title, sub, region, en, focus=0.5, dbg=False):
    P = PAL
    city = CITY[region]; kr = city == 'SEOUL'
    bg = P['blue'] if kr else (P['cream'] if city else P['ivory'])
    fg = WHITE if kr else INK
    im, face = frame_subject(n, id_, k)
    # tint the photo slightly toward the panel colour so both read as one picture
    tint = Image.new('RGBA', (1280, 720), bg + (P['tint'],)); im.alpha_composite(tint)
    # panel colour melts into the photo
    m = Image.new('L', (1280, 1)); m.putdata([int(255 * (1 if x < 400 else max(0, 1 - (x - 400) / 300) ** 1.6)) for x in range(1280)])
    pan = Image.new('RGBA', (1280, 720), bg + (255,)); pan.putalpha(m.resize((1280, 720))); im.alpha_composite(pan)
    # soft vignette on the photo side
    vg = Image.new('L', (1280, 720), 0); dv = ImageDraw.Draw(vg)
    for i in range(50): dv.rectangle((i * 3, i * 3, 1280 - i * 3, 720 - i * 3), outline=int(P['vig'] * (1 - i / 50) ** 2))
    vgi = Image.new('RGBA', (1280, 720), (10, 10, 20, 255)); vgi.putalpha(vg); im.alpha_composite(vgi)
    d = ImageDraw.Draw(im)
    if kr:
        mo = Image.new('RGBA', (1280, 720), (0, 0, 0, 0)); ImageDraw.Draw(mo).ellipse((300, -100, 480, 80), fill=SAND + (255,)); im.alpha_composite(mo)
        comma(im, 392, 6, 44, bg)
    else:
        comma(im, 410, 46, 52, INK)
    head = ['MENUHA', f'IN {city}'] if city else ['ENSEMBLE', 'MENUHA']
    fa = fit(d, head, AN, 320, 76); y = 44
    for l in head:
        d.text((50, y), l, font=fa, fill=fg); y += int(fa.size * 1.06)
    y += 22
    ft = fit(d, title, SR6, 440, 54 if len(title) == 1 else 44, 28)
    for l in title:
        d.text((50, y), l, font=ft, fill=fg); y += int(ft.size * 1.34)
    if en and ' '.join(title).lower() != en.lower():
        d.text((52, y + 2), en, font=fit(d, [en], ISI, 440, 38, 24), fill=P['acc_kr'] if kr else P['acc']); y += 46
    d.text((52, y + 6), sub, font=fit(d, [sub], SANS, 440, 19, 13), fill=(222, 228, 240) if kr else MUTE)
    lc = (236, 240, 248, 235) if kr else INK + (200,); gc = P['gold_kr'] + (255,) if kr else P['acc'] + (255,)
    if kr: seoul(im, 28, 700, 420, lc, gc)
    elif city: ny(im, 28, 700, 420, lc, gc)
    else: ny(im, 24, 700, 210, lc, gc); seoul(im, 240, 700, 210, lc, gc)
    if dbg:
        fx, fy, fh = face; ImageDraw.Draw(im).rectangle((fx - fh / 2, fy - fh / 2, fx + fh / 2, fy + fh / 2), outline=(255, 0, 0), width=3)
    im.convert('RGB').save(f'{OUT}AB2{P["tag"]}_{n:02d}{"_dbg" if dbg else ""}.jpg', quality=93)


# ---------- C2: editorial (C) updated — performer centred, Y2 bright grade, big condensed English title, city tag + line drawing ----------
EN_ALL = {1: 'Open Concert 2026', 2: 'Live in Albany', 3: 'Papageno', 4: 'Live in New Jersey', 5: 'Healing Concert',
    6: 'Wonderful Peace', 7: 'Messiah', 8: 'All the Way', 9: "My Father's World", 10: 'Under His Shadow', 11: 'My God',
    12: 'My Hometown', 13: 'God Will Take Care of You', 14: 'Meet Menuha', 15: 'Grace of God', 16: 'Wisdom for Life',
    17: 'Grace of God', 18: "Jochebed's Song", 19: 'Psalm 23', 20: 'A Thousand Times', 21: 'Duettino Américain',
    22: 'First Love', 23: 'Amor Dei', 24: 'Amor Dei', 25: 'Sweet Hour of Prayer', 26: 'O Holy Night',
    27: 'Christmas Medley', 28: 'Grace of God', 29: 'Trust and Obey'}
def C2(n, id_, k, title, sub, region, en=None, focus=0.5):
    PAL.clear(); PAL.update(PALS['Y2'])
    en = en or EN_ALL[n]
    city = CITY[region]; kr = city == 'SEOUL'
    im, face = frame_subject(n, id_, k, tx=640, ty=235)
    im.alpha_composite(grad(1280, 720, 0, 0.86, 0.42, 1.0, col=(12, 14, 28)))
    im.alpha_composite(grad(1280, 720, 0.30, 0, 0, 0.22, col=(12, 14, 28)))
    d = ImageDraw.Draw(im)
    # city tag: NY orange (poster accent), Seoul blue (Korean poster), both = ink
    tagc = PALS['Y2']['blue'] if kr else (ORANGE if city else INK)
    tg = city or 'NEW YORK · SEOUL'; f = F(AN, 30); w = d.textlength(tg, font=f) + 36
    d.rectangle((54, 46, 54 + w, 98), fill=tagc); d.text((72, 72), tg, font=f, fill=WHITE, anchor='lm')
    comma(im, 1214, 40, 56, (251, 247, 238))
    # big condensed English title (max 2 lines)
    words = en.upper().split(); lines = [en.upper()]
    if len(en) > 13:
        best = min(range(1, len(words)), key=lambda i: abs(len(' '.join(words[:i])) - len(' '.join(words[i:]))))
        lines = [' '.join(words[:best]), ' '.join(words[best:])]
    fe = fit(d, lines, AN, 800, 190 if len(lines) == 1 else 128, 70)
    lh = int(fe.size * 0.98); base = 720 - 96 - lh * (len(lines) - 1)
    for i, l in enumerate(lines): d.text((50, base + i * lh), l, font=fe, fill=(251, 247, 238), anchor='ls')
    kt = ' '.join(title)
    fk = fit(d, [kt], SR6, 560, 34, 22); d.text((54, 720 - 44), kt, font=fk, fill=WHITE, anchor='ls')
    d.text((54 + d.textlength(kt, font=fk) + 20, 720 - 46), sub, font=fit(d, [sub], SANS, 1180 - 54 - d.textlength(kt, font=fk) - 340, 19, 12), fill=(215, 215, 228), anchor='ls')
    lc = (251, 247, 238, 230); gc = (255, 160, 110, 255)
    # kept above YouTube's duration badge (bottom-right ~120x56)
    if kr: seoul(im, 930, 646, 300, lc, gc)
    elif city: ny(im, 930, 646, 300, lc, gc)
    else: ny(im, 930, 646, 150, lc, gc); seoul(im, 1085, 646, 150, lc, gc)
    im.convert('RGB').save(f'{OUT}C2_{n:02d}.jpg', quality=93)

if __name__ == '__main__':
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'youtube_thumbs.py')).read()
    US, KRr, UN = 'NEW YORK', 'KOREA', 'ENSEMBLE MENUHA'
    V = eval(src[src.index('V=') + 2:src.index('GR=')].strip())
    EN = {26: 'O Holy Night', 18: 'Song of Jochebed', 28: 'The Grace of God', 14: 'Meet Menuha', 12: 'My Hometown', 7: 'Messiah', 1: 'Open Concert 2026'}
    if 'C2' in sys.argv:
        for n in range(1, 30): C2(n, *V[n - 1])
        sys.exit()
    if 'AB2' in sys.argv:
        ns = range(1, 30) if 'ALL' in sys.argv else EN
        for n in ns: AB2(n, *V[n - 1], EN.get(n, ''), dbg='DBG' in sys.argv)
        sys.exit()
    for n, e in EN.items():
        for fn in ((AB,) if 'AB' in sys.argv else (A, B, C)): fn(n, *V[n - 1], e)
