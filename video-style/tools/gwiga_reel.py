"""메누하 「귀갓길」 스토리 릴스 (9:16). usage: python3 gwiga_reel.py <ep1_yeneung|ep1_docu>
인계 기준: 귀갓길 릴스 창 → 마케팅 데스크 → 영상 데스크 (12/12). 디자인 데스크 수정 4가지 반영:
 1) 시리즈 라벨 '1편 · 귀갓길' 동일 크기·색·위치  2) '다음 편에서 계속'은 y1450 위
 3) 강조 팝업 x60~920 안(오른쪽 160px 비움)  4) 첫 3초 큰 제목 y360 이상, 1편은 전광판 아래
스타일: Pretendard ExtraBold 흰색+검정 외곽선, 강조 노랑 #FFD700, 음악 없음, 현장음."""
import sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont

SC = '/tmp/claude-0/s/967157151719/scratchpad/gw/'
RAW, OUT, TXT = SC + 'src/', SC + 'out/', SC + 'txt/'
os.makedirs(OUT, exist_ok=True); os.makedirs(TXT, exist_ok=True)
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts')
FB = os.path.join(FD, 'Pretendard-Bold.otf')
FX = '/tmp/claude-0/s/967157151719/scratchpad/fontdl/package/dist/public/static/Pretendard-ExtraBold.otf'
if os.path.exists(FX): FB = FX
FM = os.path.join(FD, 'Pretendard-SemiBold.otf')
W, H = 1080, 1920
YEL, WHITE = (255, 215, 0), (255, 255, 255)


def text_png(name, lines, y, size=72, font=None, color=WHITE, stroke=7, box=False, x0=60, x1=920, lh=1.22):
    font = font or FB
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cy = y
    for ln in lines:
        s, c = (ln, color) if isinstance(ln, str) else ln
        f = ImageFont.truetype(font, size)
        while d.textlength(s, font=f) > (x1 - x0) and f.size > 30:
            f = ImageFont.truetype(font, f.size - 2)
        tw = d.textlength(s, font=f); x = x0 + ((x1 - x0) - tw) / 2
        if box:
            d.rounded_rectangle([x - 18, cy - 8, x + tw + 18, cy + f.size * 1.12 + 8], radius=14, fill=(0, 0, 0, 150))
        d.text((x, cy), s, font=f, fill=c, stroke_width=stroke, stroke_fill=(0, 0, 0))
        cy += int(f.size * lh)
    p = TXT + name + '.png'; im.save(p); return p


def render(name, clips, texts):
    ins, fc = [], []
    for i, c in enumerate(clips):
        d = c['t1'] - c['t0']
        ins += ['-ss', str(c['t0']), '-t', f'{d:.3f}', '-i', RAW + c['src']]
        z0, z1 = c.get('z', (1.0, 1.0)); cx, cy = c.get('c', (0.5, 0.5)); n = int(round(d * 30))
        fc.append(f"[{i}:v]fps=30,scale=1620:2880,zoompan=z='{z0}+({z1}-{z0})*on/{max(n-1,1)}':x='(iw-iw/zoom)*{cx}':y='(ih-ih/zoom)*{cy}':d=1:s={W}x{H}:fps=30,"
                  f"eq=contrast=1.04:saturation=1.05,setsar=1,trim=0:{d:.3f},setpts=PTS-STARTPTS[v{i}]")
        fc.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{d:.3f},asetpts=PTS-STARTPTS,afade=in:d=0.06,afade=out:st={d-0.08:.3f}:d=0.08[a{i}]")
    fc.append(''.join(f'[v{i}][a{i}]' for i in range(len(clips))) + f'concat=n={len(clips)}:v=1:a=1[vc][ac]')
    tot = sum(c['t1'] - c['t0'] for c in clips); cur, k = 'vc', len(clips)
    for t in texts:
        ins += ['-loop', '1', '-t', f'{tot:.2f}', '-i', t['png']]
        fi, fo = t.get('fi', 0.12), t.get('fo', 0.12)
        fc.append(f"[{k}:v]format=rgba,fade=in:st={t['a']:.2f}:d={fi}:alpha=1,fade=out:st={t['b']-fo:.2f}:d={fo}:alpha=1[t{k}]")
        fc.append(f"[{cur}][t{k}]overlay=0:0:enable='between(t,{t['a']:.2f},{t['b']:.2f})'[o{k}]")
        cur = f'o{k}'; k += 1
    fc.append(f"[{cur}]fade=out:st={tot-0.35:.2f}:d=0.35,format=yuv420p[vo]")
    fc.append(f"[ac]loudnorm=I=-16:TP=-1.5:LRA=9,aresample=48000,afade=out:st={tot-0.5:.2f}:d=0.5[ao]")
    fn = OUT + name + '.mp4'
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[vo]', '-map', '[ao]', '-t', f'{tot:.3f}',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '8M', '-bufsize', '16M', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', fn],
                       capture_output=True, text=True)
    print(name, 'OK' if r.returncode == 0 else r.stderr[-2500:], round(tot, 2), 's')


label = lambda n: text_png(n + '_label', ['1편 · 귀갓길'], 290, size=44, font=FM, stroke=0, box=True)

def ep1_yeneung():
    clips = [dict(src='IMG_5400.MOV', t0=1.2, t1=5.6, z=(1.0, 1.25), c=(0.45, 0.3)),
             dict(src='IMG_5400.MOV', t0=8.6, t1=12.0),
             dict(src='IMG_5401.MOV', t0=0.2, t1=4.4),
             dict(src='IMG_5401.MOV', t0=9.8, t1=12.9),
             dict(src='IMG_5403.MOV', t0=2.0, t1=6.0)]
    T = [dict(png=label('e'), a=0, b=19.1, fi=0.01, fo=0.01),
         dict(png=text_png('e1', ['12시 59분', '그랜드 센트럴 도착!'], 1250, size=82), a=0.1, b=2.2),
         dict(png=text_png('e2', ['1시 12분 기차가…', ('없다?!', YEL)], 1250, size=92), a=2.2, b=4.4),
         dict(png=text_png('e3', ['알고 보니 우리 기차는', ('펜스테이션 1시 출발', YEL), '남은 시간 단 1분!'], 1150, size=70), a=4.4, b=7.8),
         dict(png=text_png('e4', ['다음 기차는', ('새벽 5시 반?!', YEL)], 700, size=112), a=7.8, b=12.0),
         dict(png=text_png('e5', ['택시 타면 4분!', ('근데 40불?!', YEL)], 700, size=104), a=12.0, b=15.1),
         dict(png=text_png('e6', ['카메라 2대, 마이크 5개', '악기, 가방까지 풀세트', ('과연 집에 갈 수 있을까?', YEL)], 950, size=66), a=15.1, b=19.1),
         dict(png=text_png('e7', ['다음 편에서 계속'], 1360, size=54, font=FM, stroke=5), a=17.2, b=19.1)]
    render('20261213_메누하_귀갓길 1편_예능_v1', clips, T)

def ep1_docu():
    clips = [dict(src='IMG_5400.MOV', t0=0.2, t1=5.6, z=(1.0, 1.2), c=(0.45, 0.3)),
             dict(src='IMG_5400.MOV', t0=8.6, t1=12.6),
             dict(src='IMG_5401.MOV', t0=0.2, t1=5.6),
             dict(src='IMG_5401.MOV', t0=9.4, t1=12.9),
             dict(src='IMG_5403.MOV', t0=2.0, t1=8.0)]
    s = dict(size=60, font=FM, stroke=5)
    T = [dict(png=label('d'), a=0, b=24.3, fi=0.01, fo=0.01),
         dict(png=text_png('d1', ['12시 59분.', '그들은 아직 몰랐다.'], 1250, **s), a=0.3, b=2.8, fi=0.5, fo=0.4),
         dict(png=text_png('d2', ['오늘 그랜드 센트럴에는,', '1시 12분 기차가 없다는 것을…'], 1250, **s), a=2.8, b=5.4, fi=0.4, fo=0.4),
         dict(png=text_png('d3', ['그들의 기차는,', '펜스테이션 1시 출발.'], 1250, **s), a=5.5, b=7.6, fi=0.4, fo=0.3),
         dict(png=text_png('d4', ['그들이 깨달았을 땐,', '출발 1분 전이었다.'], 1250, **s), a=7.6, b=9.4, fi=0.3, fo=0.4),
         dict(png=text_png('d5', ['택시는 단 4분 거리.', '그러나, 40불이었다.'], 1250, **s), a=9.5, b=14.8, fi=0.5, fo=0.4),
         dict(png=text_png('d6', ['그리고 우리가 가진 짐은…', '카메라 두 대, 마이크 다섯 개,', '악기, 가방…'], 1180, **s), a=14.8, b=18.3, fi=0.4, fo=0.4),
         dict(png=text_png('d7', ['그들은 집을', '어떻게 갔을까요?'], 1250, **s), a=18.4, b=21.4, fi=0.5, fo=0.4),
         dict(png=text_png('d8', ['다음 편에서.'], 1360, **s), a=21.6, b=24.3, fi=0.5, fo=0.3)]
    render('20261213_메누하_귀갓길 1편_다큐_v1', clips, T)

if __name__ == '__main__':
    globals()[sys.argv[1]]()
