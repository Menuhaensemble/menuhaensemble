from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys
import os as _os
FD = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'fonts', '')
W, H = 1080, 1920
GOLD = (222, 190, 120)
YEL = (255, 214, 10)

def F(name, size):
    return ImageFont.truetype(FD + name, size)

SERIF_KR = 'noto-serif-kr-v32-korean_latin-300.ttf'
SERIF_KR_M = 'noto-serif-kr-v32-korean_latin-500.ttf'
CG_IT = 'cormorant-garamond-v21-latin-italic.ttf'
CG = 'cormorant-garamond-v21-latin-500.ttf'
POP = 'black-han-sans-v24-korean-regular.ttf'
POP_S = 'noto-sans-kr-v40-korean_latin-900.ttf'


def spaced(d, xy, text, font, fill, spacing, anchor_center=True):
    widths = [d.textlength(c, font=font) for c in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = xy[0] - total / 2 if anchor_center else xy[0]
    for c, w in zip(text, widths):
        d.text((x, xy[1]), c, font=font, fill=fill)
        x += w + spacing


def rich_line(d, cx, y, parts, font, stroke=0, sfill=None):
    """parts: list of (text, color). centred."""
    total = sum(d.textlength(t, font=font) for t, _ in parts)
    x = cx - total / 2
    for t, col in parts:
        d.text((x, y), t, font=font, fill=col, stroke_width=stroke, stroke_fill=sfill)
        x += d.textlength(t, font=font)


def gradient(img, top=False, h=900, a=210):
    g = Image.new('L', (1, h))
    for i in range(h):
        g.putpixel((0, i), int(a * (i / h) ** 1.6) if not top else int(a * (1 - i / h) ** 1.6))
    g = g.resize((W, h))
    black = Image.new('RGB', (W, h), (8, 8, 12))
    y = 0 if top else H - h
    img.paste(black, (0, y), g)


def cinema(img, lines, en=None, label=True, y=1430, big=None):
    gradient(img)
    gradient(img, top=True, h=380, a=150)
    d = ImageDraw.Draw(img)
    if label:
        spaced(d, (W / 2, 120), 'MENUHA ENSEMBLE', F(CG, 30), (235, 228, 214), 9)
        spaced(d, (W / 2, 166), '12 . 6 . 2026   ·   NEW GATE CHURCH OF NEW YORK', F(CG, 22), GOLD, 4)
    if big:
        f = F(CG_IT, 150)
        d.text((W / 2, y - 140), big, font=f, fill=GOLD, anchor='mm')
    f = F(SERIF_KR, 56)
    for i, parts in enumerate(lines):
        rich_line(d, W / 2, y + i * 86, parts, f)
    if en:
        yy = y + len(lines) * 86 + 26
        d.line((W / 2 - 40, yy, W / 2 + 40, yy), fill=GOLD, width=2)
        d.text((W / 2, yy + 46), en, font=F(CG_IT, 38), fill=(225, 218, 204), anchor='mm')


def pop(img, lines, sticker=None, y=1150, sticker_y=520, rot=-6, size=84, ssize=150):
    d = ImageDraw.Draw(img)
    f = F(POP, size)
    for i, parts in enumerate(lines):
        rich_line(d, W / 2, y + i * (size + 22), parts, f, stroke=9, sfill=(0, 0, 0))
    if sticker:
        txt, col = sticker
        fs = F(POP, ssize)
        tw = int(d.textlength(txt, font=fs)) + 80
        layer = Image.new('RGBA', (tw, 240), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.text((tw / 2, 120), txt, font=fs, fill=col, anchor='mm', stroke_width=14, stroke_fill=(20, 20, 20))
        sh = layer.copy().filter(ImageFilter.GaussianBlur(8))
        layer = layer.rotate(rot, expand=True, resample=Image.BICUBIC)
        sh = sh.rotate(rot, expand=True, resample=Image.BICUBIC)
        px = int(W / 2 - layer.width / 2)
        img.paste((0, 0, 0), (px + 8, sticker_y + 10), sh.split()[3].point(lambda v: v // 2))
        img.paste(layer, (px, sticker_y), layer)
    # small tag top-left like a vlog
    tf = F(POP_S, 34)
    d.rounded_rectangle((50, 110, 50 + d.textlength('12.6 뉴욕 뉴게이트교회', font=tf) + 44, 172), 30, fill=(255, 255, 255))
    d.text((72, 116), '12.6 뉴욕 뉴게이트교회', font=tf, fill=(20, 20, 20))


W_ = (245, 240, 230)
WH = (255, 255, 255)
