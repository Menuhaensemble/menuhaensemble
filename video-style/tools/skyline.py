"""Line-drawing city motifs for MENUHA (기술_디자인: clean line drawing, gold accents).
ny(img, x, base, w, line, gold)    : Statue of Liberty (gold torch) · Brooklyn Bridge (bulbs) · Empire State (gold star) · Chrysler · brownstone + water tank
seoul(img, x, base, w, line, gold) : palace gate (bulbs) · mountain ridge · Namsan Tower (gold star) · hanok roofs
Drawn in a 520x190 local box (baseline y=190), supersampled 4x."""
from PIL import Image, ImageDraw
S = 4
def _bez(p0, p1, p2, n=40):
    return [((1-t)**2*p0[0]+2*t*(1-t)*p1[0]+t*t*p2[0], (1-t)**2*p0[1]+2*t*(1-t)*p1[1]+t*t*p2[1]) for t in [i/n for i in range(n+1)]]
class _C:
    def __init__(s, w, line, gold, lw):
        s.k = w/520*S; s.im = Image.new('RGBA', (int(520*s.k)+8, int(232*s.k)+8), (0,0,0,0)); s.d = ImageDraw.Draw(s.im)
        s.line, s.gold, s.lw = line, gold, max(1, int(lw*S))
    def P(s, pts): return [(x*s.k+4, (y+32)*s.k+4) for x, y in pts]
    def L(s, *pts, w=None, c=None): s.d.line(s.P(pts), fill=c or s.line, width=w or s.lw, joint='curve')
    def poly(s, pts, c=None): s.d.line(s.P(pts + [pts[0]]), fill=c or s.line, width=s.lw, joint='curve')
    def dot(s, x, y, r, c=None):
        x, y = s.P([(x, y)])[0]; r *= s.k; s.d.ellipse((x-r, y-r, x+r, y+r), fill=c or s.gold)
    def star(s, x, y, r):
        import math
        pts = [(x+(r if i%2==0 else r*0.42)*math.sin(i*math.pi/5), y-(r if i%2==0 else r*0.42)*math.cos(i*math.pi/5)) for i in range(10)]
        s.d.polygon(s.P(pts), fill=s.gold)
    def put(s, img, x, base):
        sm = s.im.resize((s.im.width//S, s.im.height//S), Image.LANCZOS)
        img.alpha_composite(sm, (int(x)-1, int(base - 222*s.k/S)-1))

def ny(img, x, base, w, line, gold, lw=2.2):
    c = _C(w, line, gold, lw)
    c.L((0,190),(520,190))
    # Statue of Liberty
    c.poly([(18,190),(18,160),(50,160),(50,190)]); c.poly([(22,160),(26,150),(42,150),(46,160)])
    c.L((27,150),(29,112),(34,100),(40,112),(41,150)); c.L((29,128),(40,124))
    c.d.ellipse(sum(c.P([(29.5,88),(38.5,97)]),()), outline=line, width=c.lw)
    for a in [(-8,-6),(-4,-9),(0,-10),(4,-9),(8,-6)]: c.L((34,90),(34+a[0],90+a[1]))
    c.L((38,104),(45,74)); c.d.polygon(c.P([(42,74),(48,74),(46.5,64),(45,60),(43.5,64)]), fill=gold)
    c.poly([(26,104),(22,118),(28,120)])
    # Brooklyn Bridge
    dk = 152
    c.L((70,dk),(340,dk)); c.L((70,dk+6),(340,dk+6))
    for tx in (140, 270):
        c.poly([(tx-14,190),(tx-14,84),(tx+14,84),(tx+14,190)])
        for ox in (-7, 7):
            c.L((tx+ox-4,dk-4),(tx+ox-4,112),(tx+ox,104),(tx+ox+4,112),(tx+ox+4,dk-4))
    cab = _bez((140,86),(205,170),(270,86))
    c.L(*cab); c.L(*_bez((70,dk),(108,138),(140,86))); c.L(*_bez((270,86),(302,138),(340,dk)))
    for i in range(3, len(cab)-3, 3):
        px, py = cab[i]; c.L((px,py),(px,dk), w=max(1,c.lw//2)); c.dot(px, py, 1.8)
    # Empire State
    ex = 392
    c.poly([(ex-24,190),(ex-24,118),(ex+24,118),(ex+24,190)]); c.poly([(ex-16,118),(ex-16,86),(ex+16,86),(ex+16,118)])
    c.poly([(ex-9,86),(ex-9,62),(ex+9,62),(ex+9,86)]); c.poly([(ex-4,62),(ex-4,46),(ex+4,46),(ex+4,62)]); c.L((ex,46),(ex,22))
    for vx in (-12,-4,4,12): c.L((ex+vx,124),(ex+vx,184), w=max(1,c.lw//2))
    c.star(ex, 14, 8)
    # Chrysler
    cx = 448
    c.poly([(cx-12,190),(cx-12,110),(cx+12,110),(cx+12,190)])
    for i, r in enumerate([12, 9, 6]): c.L((cx-r,110-i*12),(cx,98-i*12-4),(cx+r,110-i*12))
    c.L((cx,74),(cx,52))
    # brownstone + water tank
    c.poly([(470,190),(470,150),(518,150),(518,190)]); c.L((476,168),(484,168)); c.L((494,168),(502,168)); c.L((476,180),(512,180))
    c.poly([(492,150),(492,132),(508,132),(508,150)]); c.L((490,132),(500,124),(510,132)); c.L((494,150),(492,158))
    c.put(img, x, base)

def seoul(img, x, base, w, line, gold, lw=2.2):
    c = _C(w, line, gold, lw)
    c.L((0,190),(520,190))
    # mountain ridge with Namsan peak
    ridge = _bez((206,150),(226,70),(300,92)) + _bez((300,92),(400,150),(520,118))[1:]
    c.L(*ridge)
    # Namsan Tower on ridge (~x 262)
    tx, ty = 262, 78
    c.L((tx-5,ty),(tx-3,32)); c.L((tx+5,ty),(tx+3,32))
    c.d.ellipse(sum(c.P([(tx-13,20),(tx+13,34)]),()), outline=line, width=c.lw)
    c.L((tx-7,20),(tx-5,14),(tx+5,14),(tx+7,20)); c.L((tx,14),(tx,-6)); c.star(tx, -12, 7)
    # palace gate (Gwanghwamun-like)
    c.poly([(26,190),(26,156),(196,156),(196,190)])
    c.L((92,190),(92,172)); c.L(*_bez((92,172),(111,152),(130,172))); c.L((130,172),(130,190))
    def roof(x0, x1, y, h, lift):
        c.L((x0-lift*2.6,y-lift),*_bez((x0-lift*2.6,y-lift),(x0,y+2),(x0+30,y))[1:], (x1-30,y), *_bez((x1-30,y),(x1,y+2),(x1+lift*2.6,y-lift))[1:])
        ins = h * 1.3
        c.L((x0-lift*2.6,y-lift),(x0+ins,y-h)); c.L((x1+lift*2.6,y-lift),(x1-ins,y-h)); c.L((x0+ins-4,y-h-3),(x0+ins,y-h),(x1-ins,y-h),(x1-ins+4,y-h-3))
        return _bez((x0-lift*2.6,y-lift),(x0,y+2),(x0+30,y))
    eave = roof(30, 192, 150, 18, 6)
    for px in range(40, 186, 12): c.L((px,150),(px,156), w=max(1,c.lw//2))
    c.poly([(62,130),(62,118),(160,118),(160,130)])
    roof(60, 162, 116, 16, 5)
    for px in range(24, 200, 9): c.dot(px, 151 if 30<px<192 else 148, 1.7)
    # hanok roofs
    for hx, hw in ((330, 80), (430, 74)):
        c.poly([(hx+6,190),(hx+6,168),(hx+hw-6,168),(hx+hw-6,190)])
        c.L((hx+hw/2,168),(hx+hw/2,190), w=max(1,c.lw//2))
        roof(hx+10, hx+hw-10, 166, 14, 5)
    c.put(img, x, base)
