# 따뜻한 연말 오버레이: 금빛 보케 + 잔잔한 눈. 540x960 RGBA, 30fps -> mov(qtrle)
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter
out, dur = sys.argv[1], float(sys.argv[2])
W, H, FPS = 540, 960, 30
N = int(dur * FPS); rng = np.random.default_rng(7)
bok = [dict(x=rng.uniform(0, W), y=rng.uniform(0, H*0.55), r=rng.uniform(14, 40), a=rng.uniform(40, 95),
            vx=rng.uniform(-3, 3), vy=rng.uniform(-4, -1), ph=rng.uniform(0, 6.28),
            c=[(255, 196, 120), (255, 170, 90), (255, 225, 170)][rng.integers(0, 3)]) for _ in range(22)]
snow = [dict(x=rng.uniform(0, W), y=rng.uniform(-H, H), r=rng.uniform(4.0, 7.5), vy=rng.uniform(22, 34),
             sw=rng.uniform(10, 22), ph=rng.uniform(0, 6.28), bl=2.2, a=215) for _ in range(26)] + \
       [dict(x=rng.uniform(0, W), y=rng.uniform(-H, H), r=rng.uniform(2.2, 3.6), vy=rng.uniform(14, 22),
             sw=rng.uniform(6, 12), ph=rng.uniform(0, 6.28), bl=1.0, a=190) for _ in range(40)]
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS),
                      '-i', '-', '-c:v', 'qtrle', out], stdin=subprocess.PIPE)
for f in range(N):
    t = f / FPS
    b = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
    for o in bok:
        x = (o['x'] + o['vx'] * t) % W; y = (o['y'] + o['vy'] * t) % (H * 0.6)
        a = int(o['a'] * (0.75 + 0.25 * np.sin(t * 0.8 + o['ph'])))
        d.ellipse((x-o['r'], y-o['r'], x+o['r'], y+o['r']), fill=(*o['c'], a))
    b = b.filter(ImageFilter.GaussianBlur(6))
    out_im = b
    for bl in (2.2, 1.0):
        s = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(s)
        for o in snow:
            if o['bl'] != bl: continue
            y = (o['y'] + o['vy'] * t) % (H + 40) - 20; x = o['x'] + o['sw'] * np.sin(t * 0.7 + o['ph'])
            ds.ellipse((x-o['r'], y-o['r'], x+o['r'], y+o['r']), fill=(255, 248, 236, o['a']))
        out_im = Image.alpha_composite(out_im, s.filter(ImageFilter.GaussianBlur(bl)))
    p.stdin.write(out_im.tobytes())
p.stdin.close(); p.wait(); print('ok', out)
