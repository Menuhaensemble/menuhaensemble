"""메누하 「귀갓길」 스토리 릴스 (9:16). usage: python3 gwiga_reel.py <ep1_yeneung|ep1_docu>
인계 기준: 귀갓길 릴스 창 → 마케팅 데스크 → 영상 데스크 (12/12). 디자인 데스크 수정 4가지 반영:
 1) 시리즈 라벨 '1편 · 귀갓길' 동일 크기·색·위치  2) '다음 편에서 계속'은 y1450 위
 3) 강조 팝업 x60~920 안(오른쪽 160px 비움)  4) 첫 3초 큰 제목 y360 이상, 1편은 전광판 아래
스타일: Pretendard ExtraBold 흰색+검정 외곽선, 강조 노랑 #FFD700, 음악 없음, 현장음."""
import sys, subprocess, os, json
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


def mute_expr(m):
    """m=(A,B): A~B 동안 음악을 거의 끄고(0.6초 페이드), B 뒤 0.8초에 걸쳐 복귀."""
    if not m: return ''
    A, B = m
    return (f",volume='if(between(t,{A},{B}),0.04,if(between(t,{A-0.6},{A}),1-(t-{A-0.6})/0.6*0.96,"
            f"if(between(t,{B},{B+0.8}),0.04+(t-{B})/0.8*0.96,1)))':eval=frame")


def render(name, clips, texts, bgm=None):
    ins, fc = [], []
    tmpd = SC + 'clips/'; os.makedirs(tmpd, exist_ok=True)
    for i, c in enumerate(clips):   # 클립을 하나씩 1080x1920으로 먼저 렌더 (4K 동시 디코딩 → 메모리 부족 방지)
        d = c['t1'] - c['t0']
        z0, z1 = c.get('z', (1.0, 1.0)); cx, cy = c.get('c', (0.5, 0.5)); cx2, cy2 = c.get('c2', (cx, cy)); n = int(round(d * 30))
        N1 = max(n - 1, 1)
        land = f"crop=ih*9/16:ih:(iw-ih*9/16)*{c['land']}:0," if 'land' in c else ''
        vf = (f"fps=30,{land}scale=1620:2880,zoompan=z='{z0}+({z1}-{z0})*on/{N1}':x='(iw-iw/zoom)*({cx}+({cx2}-{cx})*on/{N1})':y='(ih-ih/zoom)*({cy}+({cy2}-{cy})*on/{N1})':d=1:s={W}x{H}:fps=30,"
              f"eq=contrast=1.04:saturation=1.05,setsar=1")
        if c.get('spd'):   # 빨리 감기
            vf += f",setpts=PTS/{c['spd']}"
            c['_d'] = d / c['spd']
        if c.get('rev'):   # 되감기 효과: 거꾸로 + 빠르게 + 살짝 흐림
            vf += f",reverse,setpts=PTS/{c['rev']},boxblur=2:1,eq=saturation=0.6"
        if c.get('blur'):
            bx, by, bw, bh = c['blur']
            vf += f",split[m][b];[b]crop={bw}:{bh}:{bx}:{by},boxblur=28:3[bb];[m][bb]overlay={bx}:{by}"
        tf = tmpd + f"{name}_{i:02d}.mov"
        if c.get('rev'):
            od = d / c['rev']
            r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(c['t0']), '-t', f'{d:.3f}', '-i', os.path.join(RAW, c['src']),
                                *(['-i', c['sfx']] if c.get('sfx') else ['-f', 'lavfi', '-t', f'{od:.3f}', '-i', 'anullsrc=r=48000:cl=stereo']),
                                '-filter_complex', f"[0:v]{vf}[vo];[1:a]aformat=sample_rates=48000:channel_layouts=stereo,apad[ao]", '-map', '[vo]', '-map', '[ao]', '-t', f'{od:.3f}',
                                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-c:a', 'pcm_s16le', tf], capture_output=True, text=True)
            if r.returncode: print(r.stderr[-1500:]); return
            c['_d'] = od
            ins += ['-i', tf]
            fc.append(f"[{i}:v]trim=0:{od:.3f},setpts=PTS-STARTPTS[v{i}]")
            fc.append(f"[{i}:a]atrim=0:{od:.3f},asetpts=PTS-STARTPTS[a{i}]")
            continue
        od = c.get('_d', d)
        if c.get('spd'):
            r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-ss', str(c['t0']), '-t', f'{d:.3f}', '-i', os.path.join(RAW, c['src']),
                                '-f', 'lavfi', '-t', f'{od:.3f}', '-i', 'anullsrc=r=48000:cl=stereo',
                                '-filter_complex', f"[0:v]{vf}[vo]", '-map', '[vo]', '-map', '1:a', '-t', f'{od:.3f}',
                                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-c:a', 'pcm_s16le', tf], capture_output=True, text=True)
            if r.returncode: print(r.stderr[-1500:]); return
            ins += ['-i', tf]
            fc.append(f"[{i}:v]trim=0:{od:.3f},setpts=PTS-STARTPTS[v{i}]")
            fc.append(f"[{i}:a]atrim=0:{od:.3f},asetpts=PTS-STARTPTS[a{i}]")
            continue
        r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-ss', str(c['t0']), '-t', f'{d:.3f}', '-i', os.path.join(RAW, c['src']),
                            '-filter_complex', f"[0:v]{vf}[vo]", '-map', '[vo]', '-map', '0:a:0', '-t', f'{d:.3f}',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '2', tf], capture_output=True, text=True)
        if r.returncode: print(r.stderr[-1500:]); return
        ins += ['-i', tf]
        fc.append(f"[{i}:v]trim=0:{d:.3f},setpts=PTS-STARTPTS[v{i}]")
        fc.append(f"[{i}:a]atrim=0:{d:.3f},asetpts=PTS-STARTPTS,volume={c.get('vol', 1.0)},afade=in:d=0.06,afade=out:st={d-0.08:.3f}:d=0.08[a{i}]")
    fc.append(''.join(f'[v{i}][a{i}]' for i in range(len(clips))) + f'concat=n={len(clips)}:v=1:a=1[vc][ac]')
    tot = sum(c.get('_d', c['t1'] - c['t0']) for c in clips); cur, k = 'vc', len(clips)
    for t in texts:
        ins += ['-loop', '1', '-t', f'{tot:.2f}', '-i', t['png']]
        fi, fo = t.get('fi', 0.12), t.get('fo', 0.12)
        fc.append(f"[{k}:v]format=rgba,fade=in:st={t['a']:.2f}:d={fi}:alpha=1,fade=out:st={t['b']-fo:.2f}:d={fo}:alpha=1[t{k}]")
        fc.append(f"[{cur}][t{k}]overlay=0:0:enable='between(t,{t['a']:.2f},{t['b']:.2f})'[o{k}]")
        cur = f'o{k}'; k += 1
    fc.append(f"[{cur}]fade=out:st={tot-0.35:.2f}:d=0.35,format=yuv420p[vo]")
    if bgm:
        ins += ['-ss', f"{bgm['ss']:.3f}", '-t', f'{tot:.3f}', '-i', bgm['src']]
        st = bgm.get('start', 0.0)
        fc.append(f"[ac]volume={bgm.get('voice',1.0)},asplit=2[ac1][ac2]")
        fc.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={bgm.get('vol',0.5)},afade=in:d={bgm.get('fin',0.05)},adelay={int(st*1000)}:all=1" + mute_expr(bgm.get('mute')) + "[bed]")
        fc.append("[bed][ac2]sidechaincompress=threshold=0.03:ratio=8:attack=10:release=350[bedd]")
        fc.append(f"[ac1][bedd]amix=inputs=2:normalize=0,loudnorm=I=-15:TP=-2:LRA=11,afade=out:st={tot-0.6:.2f}:d=0.6,alimiter=limit=0.7:level=disabled,volume=0.95[ao]")
    else:
        fc.append(f"[ac]loudnorm=I=-16:TP=-1.5:LRA=9,aresample=48000,afade=out:st={tot-0.5:.2f}:d=0.5[ao]")
    fn = OUT + name + '.mp4'
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[vo]', '-map', '[ao]', '-t', f'{tot:.3f}',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '8M', '-bufsize', '16M', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-ac', '2', '-movflags', '+faststart', fn],
                       capture_output=True, text=True)
    print(name, 'OK' if r.returncode == 0 else r.stderr[-2500:], round(tot, 2), 's')


label = lambda n, ep=1: text_png(n + '_label', [f'{ep}편 · 귀갓길'], 290, size=44, font=FM, stroke=0, box=True)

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

BGM22 = '/tmp/claude-0/s/967157151719/scratchpad/o1212/yt7/m22src'   # 메누하 2022 크리스마스 메들리(자체 연주)

def sub(n, t, y=1300, size=58):   # 말소리 자막
    return text_png(n, [t], y, size=size, font=FB, stroke=6)

def ep1_v2():
    """콜드오픈(셀카 대화) → 30분 전 플래시백 → 걷기 결심 → 2편 예고."""
    clips = [dict(src='IMG_5406.MOV', t0=0.55, t1=5.25, z=(1.05, 1.12), c=(0.5, 0.35)),
             dict(src='IMG_5406.MOV', t0=5.25, t1=8.65, z=(1.12, 1.2), c=(0.5, 0.35)),
             dict(src='IMG_5406.MOV', t0=8.65, t1=10.9, z=(1.25, 1.45), c=(0.45, 0.3)),
             dict(src='IMG_5400.MOV', t0=1.2, t1=3.4, z=(1.0, 1.35), c=(0.45, 0.3)),
             dict(src='IMG_5400.MOV', t0=8.6, t1=10.6, z=(1.1, 1.2)),
             dict(src='IMG_5401.MOV', t0=0.4, t1=2.3),
             dict(src='IMG_5401.MOV', t0=9.8, t1=11.7, z=(1.0, 1.15), c=(0.5, 0.5)),
             dict(src='IMG_5403.MOV', t0=2.0, t1=5.0)]
    e = [0]
    for c in clips: e.append(e[-1] + c['t1'] - c['t0'])
    tot = e[-1]
    T = [dict(png=text_png('v2_hook', ['공연 하루 전 새벽 1시', ('뉴욕에서 기차를 놓쳤다', YEL)], 380, size=76), a=0, b=e[2], fi=0.01),
         dict(png=label('v2'), a=e[2], b=tot, fi=0.1, fo=0.01),
         dict(png=sub('v2_s1', '"지금 무슨 상황이죠?"'), a=0.15, b=2.7),
         dict(png=sub('v2_s2', '"일단… 좋은 상황은 아닙니다"'), a=2.75, b=e[1]),
         dict(png=sub('v2_s3', '"저희 기차 어디 갔죠?"'), a=e[1] + 0.05, b=e[2]),
         dict(png=text_png('v2_s4', ['"출발했어요"'], 1250, size=96, color=YEL), a=e[2] + 0.05, b=e[3]),
         dict(png=text_png('v2_fb', ['(30분 전, 그랜드 센트럴)'], 1520, size=50, font=FM, stroke=5), a=e[3], b=e[4]),
         dict(png=text_png('v2_f1', ['1시 12분 기차가…', ('없다?!', YEL)], 1250, size=92), a=e[3] + 0.05, b=e[4]),
         dict(png=text_png('v2_f2', ['우리 기차는 펜스테이션 1시', ('남은 시간 1분', YEL)], 1200, size=72), a=e[4], b=e[5]),
         dict(png=text_png('v2_f3', ['다음 기차', ('새벽 5시 반', YEL)], 720, size=104), a=e[5], b=e[6]),
         dict(png=text_png('v2_f4', ['택시 4분', ('40불?!', YEL)], 720, size=112), a=e[6], b=e[7]),
         dict(png=text_png('v2_f5', ['그래서 걷기로 했다', ('카메라 2대 · 마이크 5개 · 악기 · 캐리어', YEL)], 1150, size=66), a=e[7], b=tot - 1.4),
         dict(png=text_png('v2_end', ['2편: 짐 들고 맨해튼 횡단', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 1.4, b=tot)]
    render('20261213_메누하_귀갓길 1편_v2', clips, T, bgm=dict(src=BGM22, ss=60.0, start=e[3] - 0.05, vol=0.55, voice=1.0))

def ep2_v1():
    """1편 공식: 실제 대화 콜드오픈 + 위 상황 문구 → 노랑 펀치 → '15분 전' 플래시백 2초 컷 → 2편 예고+팔로우."""
    clips = [dict(src='IMG_3405.MOV', t0=5.5, t1=7.5, z=(1.0, 1.08)),
             dict(src='IMG_3405.MOV', t0=17.3, t1=19.4, z=(1.05, 1.12)),
             dict(src='IMG_3405.MOV', t0=21.3, t1=23.4, z=(1.12, 1.2)),
             dict(src='IMG_5404.MOV', t0=0.3, t1=2.3),
             dict(src='IMG_5409.MOV', t0=1.2, t1=4.1, z=(1.05, 1.1), c=(0.5, 0.35)),
             dict(src='IMG_5409.MOV', t0=5.0, t1=7.4, z=(1.1, 1.3), c=(0.5, 0.35)),
             dict(src='IMG_3404.MOV', t0=2.0, t1=4.5),
             dict(src='IMG_5409.MOV', t0=24.2, t1=26.6),
             dict(src='IMG_3405.MOV', t0=23.4, t1=25.4),
             dict(src='IMG_3405.MOV', t0=46.0, t1=48.6, z=(1.0, 1.1))]
    e = [0]
    for c in clips: e.append(e[-1] + c['t1'] - c['t0'])
    tot = e[-1]
    T = [dict(png=text_png('w2_hook', ['택시비 40불 아끼려고', ('짐 들고 맨해튼 횡단 중', YEL)], 380, size=76), a=0, b=e[3], fi=0.01),
         dict(png=label('w2', 2), a=e[3], b=tot, fi=0.1, fo=0.01),
         dict(png=sub('w2_s1', '"지금 새벽 1시 반이에요"'), a=0.1, b=e[1]),
         dict(png=sub('w2_s2', '"이 짐들은 다 뭔가요?"'), a=e[1] + 0.05, b=e[2]),
         dict(png=text_png('w2_s3', ['"내일 쓸', '카메라랑 마이크 장비예요"'], 1250, size=76, color=YEL), a=e[2] + 0.05, b=e[3]),
         dict(png=text_png('w2_fb', ['(15분 전, 브라이언트 파크)'], 1520, size=50, font=FM, stroke=5), a=e[3], b=e[4]),
         dict(png=text_png('w2_f1', ['출발!', ('펜스테이션까지 걸어서', YEL)], 1200, size=80), a=e[3] + 0.05, b=e[4]),
         dict(png=sub('w2_s4', '"지나가는 길에 브라이언트 파크가 있네요"', size=52), a=e[4] + 0.05, b=e[5]),
         dict(png=sub('w2_s5', '"너무 예쁘죠? 안 보이시나요?"'), a=e[5] + 0.05, b=e[6]),
         dict(png=text_png('w2_p1', ['(짐 때문에 안 보임)'], 720, size=80, color=YEL), a=e[5] + 0.9, b=e[6]),
         dict(png=text_png('w2_f2', ['교대!', ('이번엔 악기 + 캐리어', YEL)], 720, size=96), a=e[6], b=e[7]),
         dict(png=sub('w2_s6', '"저 앞에 보이는 곳이 타임스퀘어입니다"', size=52), a=e[7] + 0.05, b=e[8]),
         dict(png=text_png('w2_p2', ['펜스테이션은 아직…'], 720, size=96, color=YEL), a=e[7] + 1.0, b=e[8]),
         dict(png=text_png('w2_s7', ['"쉬었다 갈까요?"'], 1250, size=90, color=YEL), a=e[8] + 0.05, b=e[9]),
         dict(png=text_png('w2_end', ['3편: 고생 끝, 보상은?', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=e[9], b=tot)]
    render('20261214_메누하_귀갓길 2편_v1', clips, T, bgm=dict(src=BGM22, ss=75.0, start=e[3] - 0.05, vol=0.55, voice=1.0))

def ep2_v2():
    """2편 = 마지막 편(대표 결정 12/12: 2편까지만). 1편 공식 + '감사하네요/감사하다네요' 감동 비트 + 칙필레 보상 엔딩."""
    BL = (650, 60, 300, 640)   # 기차 안 변호사 광고 포스터
    clips = [dict(src='IMG_3405.MOV', t0=5.5, t1=7.5, z=(1.0, 1.08)),
             dict(src='IMG_3405.MOV', t0=17.3, t1=19.4, z=(1.05, 1.12)),
             dict(src='IMG_3405.MOV', t0=21.3, t1=23.4, z=(1.12, 1.2)),
             dict(src='IMG_5409.MOV', t0=1.2, t1=4.1, z=(1.05, 1.1), c=(0.5, 0.35)),
             dict(src='IMG_5409.MOV', t0=5.0, t1=7.4, z=(1.1, 1.3), c=(0.5, 0.35)),
             dict(src='IMG_3404.MOV', t0=2.0, t1=4.5),
             dict(src='IMG_3405.MOV', t0=23.4, t1=25.4),
             dict(src='IMG_5408.MOV', t0=16.5, t1=20.3, z=(1.05, 1.1), c=(0.4, 0.4)),
             dict(src='IMG_5408.MOV', t0=20.3, t1=24.3, z=(1.1, 1.25), c=(0.4, 0.4)),
             dict(src='IMG_3407.MOV', t0=10.0, t1=13.6, blur=BL),
             dict(src='IMG_3407.MOV', t0=80.0, t1=83.0, blur=(720, 120, 360, 720))]
    e = [0]
    for c in clips: e.append(e[-1] + c['t1'] - c['t0'])
    tot = e[-1]
    T = [dict(png=text_png('x2_hook', ['택시비 40불 아끼려고', ('짐 들고 맨해튼 횡단 중', YEL)], 380, size=76), a=0, b=e[3], fi=0.01),
         dict(png=label('x2', 2), a=e[3], b=tot - 3.0, fi=0.1, fo=0.01),
         dict(png=sub('x2_s1', '"지금 새벽 1시 반이에요"'), a=0.1, b=e[1]),
         dict(png=sub('x2_s2', '"이 짐들은 다 뭔가요?"'), a=e[1] + 0.05, b=e[2]),
         dict(png=text_png('x2_s3', ['"내일 쓸', '카메라랑 마이크 장비예요"'], 1250, size=76, color=YEL), a=e[2] + 0.05, b=e[3]),
         dict(png=text_png('x2_fb', ['(15분 전, 브라이언트 파크)'], 1520, size=50, font=FM, stroke=5), a=e[3], b=e[4]),
         dict(png=sub('x2_s4', '"지나가는 길에 브라이언트 파크가 있네요"', size=52), a=e[3] + 0.05, b=e[4]),
         dict(png=sub('x2_s5', '"너무 예쁘죠? 안 보이시나요?"'), a=e[4] + 0.05, b=e[5]),
         dict(png=text_png('x2_p1', ['(짐 때문에 안 보임)'], 720, size=80, color=YEL), a=e[4] + 0.9, b=e[5]),
         dict(png=text_png('x2_f2', ['교대!', ('이번엔 악기 + 캐리어', YEL)], 720, size=96), a=e[5], b=e[6]),
         dict(png=text_png('x2_s7', ['"쉬었다 갈까요?"'], 1250, size=90, color=YEL), a=e[6] + 0.05, b=e[7]),
         dict(png=sub('x2_s8', '"뉴욕 야경도 보면서 걸어가고…"'), a=e[7] + 0.05, b=e[8]),
         dict(png=sub('x2_s9', '"감사하네요"', size=66), a=e[8] + 0.05, b=e[8] + 1.9),
         dict(png=text_png('x2_s10', ['"감사하다네요"'], 1250, size=104, color=YEL), a=e[8] + 1.9, b=e[9]),
         dict(png=text_png('x2_r', ['펜스테이션 도착, 기차 탑승', ('보상은 칙필레', YEL)], 1250, size=76), a=e[9], b=e[10]),
         dict(png=text_png('x2_end', ['귀갓길 끝.', ('다음 이야기도 팔로우하고 보기', YEL)], 1200, size=64), a=e[10], b=tot),
         dict(png=text_png('x2_brand', ['MENUHA ENSEMBLE'], 1420, size=40, font=FM, stroke=4), a=e[10], b=tot)]
    render('20261214_메누하_귀갓길 2편_v2', clips, T, bgm=dict(src=BGM22, ss=75.0, start=e[3] - 0.05, vol=0.55, voice=1.0))

def ep2_v3():
    """2편 완결: 남은 이야기 전부(브라이언트 파크 → 횡단보도 → 타임스퀘어 → 교대 → 트리 → 감사 → 칙필레)."""
    BL = (650, 60, 300, 640)
    clips = [dict(src='IMG_3405.MOV', t0=5.5, t1=7.5, z=(1.0, 1.08)),
             dict(src='IMG_3405.MOV', t0=17.3, t1=19.4, z=(1.05, 1.12)),
             dict(src='IMG_3405.MOV', t0=21.4, t1=25.0, z=(1.12, 1.2)),
             dict(src='IMG_5404.MOV', t0=0.3, t1=2.1),
             dict(src='IMG_5409.MOV', t0=1.2, t1=4.1, z=(1.05, 1.1), c=(0.5, 0.35)),
             dict(src='IMG_5409.MOV', t0=5.0, t1=7.4, z=(1.1, 1.3), c=(0.5, 0.35)),
             dict(src='IMG_5408.MOV', t0=10.9, t1=15.0, z=(1.05, 1.1), c=(0.4, 0.4)),
             dict(src='IMG_5407.MOV', t0=2.0, t1=4.5),
             dict(src='IMG_5409.MOV', t0=24.2, t1=27.6),
             dict(src='IMG_5411.MOV', t0=17.5, t1=19.8),
             dict(src='IMG_3404.MOV', t0=2.0, t1=4.5),
             dict(src='IMG_3405.MOV', t0=50.6, t1=53.4, z=(1.0, 1.08)),
             dict(src='IMG_5408.MOV', t0=16.5, t1=20.3, z=(1.05, 1.1), c=(0.4, 0.4)),
             dict(src='IMG_5408.MOV', t0=20.3, t1=24.3, z=(1.1, 1.25), c=(0.4, 0.4)),
             dict(src='IMG_3407.MOV', t0=10.0, t1=13.6, blur=BL),
             dict(src='IMG_3407.MOV', t0=80.0, t1=83.0, blur=(720, 120, 360, 720))]
    e = [0]
    for c in clips: e.append(e[-1] + c['t1'] - c['t0'])
    tot = e[-1]
    T = [dict(png=text_png('y2_hook', ['택시비 40불 아끼려고', ('짐 들고 맨해튼 횡단 중', YEL)], 380, size=76), a=0, b=e[3], fi=0.01),
         dict(png=label('y2', 2), a=e[3], b=tot - 3.0, fi=0.1, fo=0.01),
         dict(png=sub('y2_s1', '"지금 새벽 1시 반이에요"'), a=0.1, b=e[1]),
         dict(png=sub('y2_s2', '"이 짐들은 다 뭔가요?"'), a=e[1] + 0.05, b=e[2]),
         dict(png=text_png('y2_s3', ['"카메라랑', '마이크 장비예요"'], 1250, size=84, color=YEL), a=e[2] + 0.05, b=e[3]),
         dict(png=text_png('y2_fb', ['(15분 전, 브라이언트 파크)'], 1520, size=50, font=FM, stroke=5), a=e[3], b=e[4]),
         dict(png=text_png('y2_f1', ['출발!', ('펜스테이션까지 걸어서', YEL)], 1200, size=80), a=e[3] + 0.05, b=e[4]),
         dict(png=sub('y2_s4', '"지나가는 길에 브라이언트 파크가 있네요"', size=52), a=e[4] + 0.05, b=e[5]),
         dict(png=sub('y2_s5', '"너무 예쁘죠? 안 보이시나요?"'), a=e[5] + 0.05, b=e[6]),
         dict(png=text_png('y2_p1', ['(짐 때문에 안 보임)'], 720, size=80, color=YEL), a=e[5] + 0.9, b=e[6]),
         dict(png=sub('y2_s6', '"이 짐을 들고 펜스테이션까지', size=56), a=e[6] + 0.05, b=e[6] + 2.0),
         dict(png=sub('y2_s6b', '걸어가는 중입니다"', size=56), a=e[6] + 2.0, b=e[7]),
         dict(png=text_png('y2_f3', ['횡단보도 하나 건너고'], 1250, size=76), a=e[7], b=e[8]),
         dict(png=sub('y2_s7', '"저 앞에 보이는 곳이 타임스퀘어입니다"', size=52), a=e[8] + 0.05, b=e[9]),
         dict(png=text_png('y2_p2', ['펜스테이션은 아직…'], 720, size=92, color=YEL), a=e[8] + 1.2, b=e[9]),
         dict(png=text_png('y2_f4', ['새벽 1시 16분', ('아직 걷는 중', YEL)], 1200, size=80), a=e[9], b=e[10]),
         dict(png=text_png('y2_f5', ['교대!', ('이번엔 악기 + 캐리어', YEL)], 720, size=96), a=e[10], b=e[11]),
         dict(png=sub('y2_s8', '"쉬었다 갈까요? 이 트리도 예쁜데?"', size=54), a=e[11] + 0.05, b=e[12]),
         dict(png=sub('y2_s9', '"뉴욕 야경도 보면서 걸어가고…"'), a=e[12] + 0.05, b=e[13]),
         dict(png=sub('y2_s10', '"감사하네요"', size=66), a=e[13] + 0.05, b=e[13] + 1.9),
         dict(png=text_png('y2_s11', ['"감사하다네요"'], 1250, size=104, color=YEL), a=e[13] + 1.9, b=e[14]),
         dict(png=text_png('y2_r', ['펜스테이션 도착, 기차 탑승', ('보상은 칙필레', YEL)], 1250, size=76), a=e[14], b=e[15]),
         dict(png=text_png('y2_end', ['귀갓길 끝.', ('다음 이야기도 팔로우하고 보기', YEL)], 1200, size=64), a=e[15], b=tot),
         dict(png=text_png('y2_brand', ['MENUHA ENSEMBLE'], 1420, size=40, font=FM, stroke=4), a=e[15], b=tot)]
    render('20261214_메누하_귀갓길 2편_v3', clips, T, bgm=dict(src=BGM22, ss=58.0, start=e[3] - 0.05, vol=0.55, voice=1.0))

def ep2_v4():
    """2편 완결: 남은 이야기 전부(브라이언트 파크 → 횡단보도 → 타임스퀘어 → 교대 → 트리 → 감사 → 칙필레)."""
    BL = (650, 60, 300, 640)
    clips = [dict(src='IMG_3405.MOV', t0=5.5, t1=7.5, z=(1.0, 1.08)),
             dict(src='IMG_3405.MOV', t0=17.3, t1=19.4, z=(1.05, 1.12)),
             dict(src='IMG_3405.MOV', t0=21.4, t1=25.0, z=(1.12, 1.2)),
             dict(src='IMG_5404.MOV', t0=0.3, t1=2.1),
             dict(src='IMG_5409.MOV', t0=1.2, t1=4.1, z=(1.05, 1.1), c=(0.5, 0.35)),
             dict(src='IMG_5409.MOV', t0=5.0, t1=7.4, z=(1.1, 1.3), c=(0.5, 0.35)),
             dict(src='IMG_5408.MOV', t0=10.9, t1=15.0, z=(1.05, 1.1), c=(0.4, 0.4)),
             dict(src='IMG_5407.MOV', t0=2.0, t1=4.5),
             dict(src='IMG_5409.MOV', t0=24.2, t1=27.6),
             dict(src='IMG_5411.MOV', t0=17.5, t1=19.8),
             dict(src='IMG_3404.MOV', t0=2.0, t1=4.5),
             dict(src='IMG_3405.MOV', t0=50.6, t1=53.4, z=(1.0, 1.08)),
             dict(src='IMG_5408.MOV', t0=16.5, t1=20.3, z=(1.05, 1.1), c=(0.4, 0.4)),
             dict(src='IMG_5408.MOV', t0=20.3, t1=24.6, z=(1.15, 1.7), c=(0.38, 0.38)),
             dict(src='IMG_3407.MOV', t0=10.0, t1=13.6, blur=BL),
             dict(src='IMG_3407.MOV', t0=80.0, t1=83.0, blur=(720, 120, 360, 720))]
    e = [0]
    for c in clips: e.append(e[-1] + c['t1'] - c['t0'])
    tot = e[-1]
    T = [dict(png=text_png('z2_hook', ['택시비 40불 아끼려고', ('짐 들고 맨해튼 횡단 중', YEL)], 380, size=76), a=0, b=e[3], fi=0.01),
         dict(png=label('y2', 2), a=e[3], b=tot - 3.0, fi=0.1, fo=0.01),
         dict(png=sub('z2_s1', '"지금 새벽 1시 반이에요"'), a=0.1, b=e[1]),
         dict(png=sub('z2_s2', '"이 짐들은 다 뭔가요?"'), a=e[1] + 0.05, b=e[2]),
         dict(png=text_png('z2_s3', ['"카메라랑', '마이크 장비예요"'], 1250, size=84, color=YEL), a=e[2] + 0.05, b=e[3]),
         dict(png=text_png('z2_fb', ['(15분 전, 브라이언트 파크)'], 1520, size=50, font=FM, stroke=5), a=e[3], b=e[4]),
         dict(png=text_png('z2_f1', ['출발!', ('펜스테이션까지 걸어서', YEL)], 1200, size=80), a=e[3] + 0.05, b=e[4]),
         dict(png=sub('z2_s4', '"지나가는 길에 브라이언트 파크가 있네요"', size=52), a=e[4] + 0.05, b=e[5]),
         dict(png=sub('z2_s5', '"너무 예쁘죠? 안 보이시나요?"'), a=e[5] + 0.05, b=e[6]),
         dict(png=text_png('z2_p1', ['(짐 때문에 안 보임)'], 720, size=80, color=YEL), a=e[5] + 0.9, b=e[6]),
         dict(png=sub('z2_s6', '"이 짐을 들고 펜스테이션까지', size=56), a=e[6] + 0.05, b=e[6] + 2.0),
         dict(png=sub('z2_s6b', '걸어가는 중입니다"', size=56), a=e[6] + 2.0, b=e[7]),
         dict(png=text_png('z2_f3', ['횡단보도 하나 건너고'], 1250, size=76), a=e[7], b=e[8]),
         dict(png=sub('z2_s7', '"저 앞에 보이는 곳이 타임스퀘어입니다"', size=52), a=e[8] + 0.05, b=e[9]),
         dict(png=text_png('z2_p2', ['펜스테이션은 아직…'], 720, size=92, color=YEL), a=e[8] + 1.2, b=e[9]),
         dict(png=text_png('z2_f4', ['새벽 1시 16분', ('아직 걷는 중', YEL)], 1200, size=80), a=e[9], b=e[10]),
         dict(png=text_png('z2_f5', ['교대!', ('이번엔 악기 + 캐리어', YEL)], 720, size=96), a=e[10], b=e[11]),
         dict(png=sub('z2_s8', '"쉬었다 갈까요? 이 트리도 예쁜데?"', size=54), a=e[11] + 0.05, b=e[12]),
         dict(png=sub('z2_s9', '"뉴욕 야경도 보면서 걸어가고…"'), a=e[12] + 0.05, b=e[13]),
         dict(png=text_png('z2_s10', ['"감사하네요"'], 1250, size=96), a=e[13] + 0.05, b=e[13] + 1.85),
         dict(png=text_png('z2_s11', ['"감사하다네요"'], 1250, size=128, color=YEL), a=e[13] + 1.9, b=e[14]),
         dict(png=text_png('z2_r', ['펜스테이션 도착, 기차 탑승', ('보상은 칙필레', YEL)], 1250, size=76), a=e[14], b=e[15]),
         dict(png=text_png('z2_end', ['귀갓길 끝.', ('다음 이야기도 팔로우하고 보기', YEL)], 1200, size=64), a=e[15], b=tot),
         dict(png=text_png('z2_brand', ['MENUHA ENSEMBLE'], 1420, size=40, font=FM, stroke=4), a=e[15], b=tot)]
    render('20261214_메누하_귀갓길 2편_v4', clips, T, bgm=dict(src=BGM22, ss=58.0, start=e[3] - 0.05, vol=0.55, voice=1.0, mute=(e[12] + 1.0, e[14] - 0.1)))

STOPS = ['그랜드센트럴', '브라이언트파크', '타임스퀘어', '펜스테이션']

def route_png(name, pos, y=400, stops=None):
    """경로 진행 바. pos: 0~3 (소수 = 구간 사이)."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    stops = stops or STOPS; nseg = len(stops) - 1
    x0, x1 = 120, 860; xs = [x0 + (x1 - x0) * i / nseg for i in range(nseg + 1)]
    d.rounded_rectangle([x0 - 70, y - 34, x1 + 70, y + 92], radius=24, fill=(0, 0, 0, 140))
    d.line([x0, y, x1, y], fill=(255, 255, 255, 110), width=6)
    px = x0 + (x1 - x0) * pos / nseg
    d.line([x0, y, px, y], fill=YEL + (255,), width=8)
    f = ImageFont.truetype(FM, 28)
    for i, (x, n) in enumerate(zip(xs, stops)):
        done = i <= pos + 1e-6
        r = 11
        d.ellipse([x - r, y - r, x + r, y + r], fill=(YEL + (255,)) if done else (255, 255, 255, 160))
        d.text((x, y + 30), n, font=f, fill=(255, 255, 255, 255) if done else (255, 255, 255, 150), anchor='mt')
    d.ellipse([px - 19, y - 19, px + 19, y + 19], outline=YEL + (255,), width=5)
    p = TXT + name + '.png'; im.save(p); return p

def stamp_png(name, t):
    return text_png(name, [t], 560, size=44, font=FM, stroke=4)

def ep2_v5():
    """스토리텔링판: 대표 셀카 설명으로 1편 요약 → 경로 바(그랜드센트럴→브라이언트파크→타임스퀘어→펜스테이션)
    + 시각 스탬프로 여정 진행 → '그래도…' 감사(음악 멈춤) → 도착·칙필레."""
    BL = (650, 60, 300, 640)
    clips = [dict(src='IMG_5408.MOV', t0=6.9, t1=10.9, z=(1.05, 1.1), c=(0.4, 0.4)),      # 0 그랜드센트럴로 왔다가 기차가 사라져서
             dict(src='IMG_5408.MOV', t0=10.9, t1=15.0, z=(1.1, 1.15), c=(0.4, 0.4)),     # 1 이 짐을 들고 펜스테이션까지 걸어가는 중
             dict(src='IMG_5409.MOV', t0=1.2, t1=4.1, z=(1.05, 1.1), c=(0.5, 0.35)),      # 2 브라이언트 파크가 있네요
             dict(src='IMG_5409.MOV', t0=5.0, t1=7.4, z=(1.1, 1.3), c=(0.5, 0.35)),       # 3 안 보이시나요
             dict(src='IMG_5407.MOV', t0=2.0, t1=4.5),                                    # 4 횡단보도
             dict(src='IMG_5409.MOV', t0=24.2, t1=27.6),                                  # 5 타임스퀘어
             dict(src='IMG_5411.MOV', t0=17.5, t1=19.8),                                  # 6 1:16 아직 걷는 중
             dict(src='IMG_3404.MOV', t0=2.0, t1=4.5),                                    # 7 교대
             dict(src='IMG_3405.MOV', t0=17.3, t1=19.4, z=(1.05, 1.12)),                  # 8 이 짐들은 다 뭔가요
             dict(src='IMG_3405.MOV', t0=21.4, t1=25.0, z=(1.12, 1.2)),                   # 9 카메라랑 마이크 장비예요
             dict(src='IMG_3405.MOV', t0=50.6, t1=53.4, z=(1.0, 1.08)),                   # 10 쉬었다 갈까요 트리
             dict(src='IMG_5408.MOV', t0=16.5, t1=20.3, z=(1.05, 1.1), c=(0.4, 0.4)),     # 11 뉴욕 야경도 보면서
             dict(src='IMG_5408.MOV', t0=20.3, t1=24.6, z=(1.15, 1.7), c=(0.38, 0.38)),   # 12 감사하네요/감사하다네요
             dict(src='IMG_3407.MOV', t0=10.0, t1=13.6, blur=BL),                         # 13 칙필레
             dict(src='IMG_3407.MOV', t0=80.0, t1=83.0, blur=(720, 120, 360, 720))]        # 14 엔딩
    e = [0]
    for c in clips: e.append(e[-1] + c['t1'] - c['t0'])
    tot = e[-1]
    R = lambda n, pos, a, b: dict(png=route_png(n, pos), a=a, b=b, fi=0.15, fo=0.1)
    T = [dict(png=text_png('v5_hook', ['지난 1편: 기차 놓치고, 택시 40불', ('결국 짐 들고 걷기로 했다', YEL)], 380, size=66), a=0, b=e[1], fi=0.01),
         dict(png=label('v5', 2), a=e[1], b=tot - 3.0, fi=0.1, fo=0.01),
         dict(png=sub('v5_s0', '"그랜드센트럴로 왔다가 기차가 사라져서"', size=54), a=0.1, b=e[1]),
         dict(png=sub('v5_s1', '"이 짐을 들고 펜스테이션까지 걸어가는 중입니다"', size=50), a=e[1] + 0.05, b=e[2]),
         R('v5_r0', 0.0, e[1], e[2]),
         dict(png=text_png('v5_goal', ['목표: 펜스테이션까지 걸어서'], 1500, size=50, font=FM, stroke=5, color=YEL), a=e[1] + 0.3, b=e[2]),
         # 브라이언트파크
         R('v5_r1', 1.0, e[2], e[5]), dict(png=stamp_png('v5_t1', '새벽 1:11 · 브라이언트파크'), a=e[2], b=e[4]),
         dict(png=sub('v5_s2', '"지나가는 길에 브라이언트 파크가 있네요"', size=52), a=e[2] + 0.05, b=e[3]),
         dict(png=sub('v5_s3', '"너무 예쁘죠? 안 보이시나요?"'), a=e[3] + 0.05, b=e[4]),
         dict(png=text_png('v5_p1', ['(짐 때문에 안 보임)'], 760, size=80, color=YEL), a=e[3] + 0.9, b=e[4]),
         dict(png=text_png('v5_f1', ['횡단보도 하나 건너고'], 1250, size=76), a=e[4], b=e[5]),
         # 타임스퀘어
         R('v5_r2', 2.0, e[5], e[7]), dict(png=stamp_png('v5_t2', '새벽 1:14 · 타임스퀘어'), a=e[5], b=e[6]),
         dict(png=sub('v5_s4', '"저 앞에 보이는 곳이 타임스퀘어입니다"', size=52), a=e[5] + 0.05, b=e[6]),
         dict(png=text_png('v5_p2', ['아직 반 조금 넘음'], 760, size=88, color=YEL), a=e[5] + 1.2, b=e[6]),
         dict(png=stamp_png('v5_t3', '새벽 1:16'), a=e[6], b=e[7]),
         dict(png=text_png('v5_f2', ['계속 걷는 중'], 1250, size=80), a=e[6], b=e[7]),
         # 7번가
         R('v5_r3', 2.5, e[7], e[11]), dict(png=stamp_png('v5_t4', '새벽 1:26 · 7번가'), a=e[7], b=e[8]),
         dict(png=text_png('v5_f3', ['교대!', ('이번엔 악기 + 캐리어', YEL)], 1150, size=90), a=e[7], b=e[8]),
         dict(png=stamp_png('v5_t5', '새벽 1:27'), a=e[8], b=e[10]),
         dict(png=sub('v5_s5', '"이 짐들은 다 뭔가요?"'), a=e[8] + 0.05, b=e[9]),
         dict(png=text_png('v5_s6', ['"카메라랑', '마이크 장비예요"'], 1250, size=84, color=YEL), a=e[9] + 0.05, b=e[10]),
         dict(png=sub('v5_s7', '"쉬었다 갈까요? 이 트리도 예쁜데?"', size=54), a=e[10] + 0.05, b=e[11]),
         # 감사
         dict(png=text_png('v5_g0', ['그래도…'], 760, size=80, font=FM, stroke=5), a=e[11], b=e[11] + 1.6, fi=0.4, fo=0.3),
         dict(png=sub('v5_s8', '"뉴욕 야경도 보면서 걸어가고…"'), a=e[11] + 0.05, b=e[12]),
         dict(png=text_png('v5_s9', ['"감사하네요"'], 1250, size=96), a=e[12] + 0.05, b=e[12] + 1.85),
         dict(png=text_png('v5_s10', ['"감사하다네요"'], 1250, size=128, color=YEL), a=e[12] + 1.85, b=e[13]),
         # 도착
         R('v5_r4', 3.0, e[13], e[14]), dict(png=stamp_png('v5_t6', '새벽 1:58 · 집 가는 기차 안'), a=e[13], b=e[14]),
         dict(png=text_png('v5_r', ['펜스테이션 도착!', ('보상은 칙필레', YEL)], 1250, size=80), a=e[13], b=e[14]),
         dict(png=text_png('v5_end', ['귀갓길 끝.', ('다음 이야기도 팔로우하고 보기', YEL)], 1200, size=64), a=e[14], b=tot),
         dict(png=text_png('v5_brand', ['MENUHA ENSEMBLE'], 1420, size=40, font=FM, stroke=4), a=e[14], b=tot)]
    render('20261214_메누하_귀갓길 2편_v5', clips, T, bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.55, voice=1.0, mute=(e[11] + 1.0, e[13] - 0.1)))

def nar(n, t, y=1300, size=56):   # 나레이션 자막(대본 그대로)
    return text_png(n, [t] if isinstance(t, str) else t, y, size=size, font=FB, stroke=6)

EP2_NAR = []   # (시작, 끝, 대본) → 나레이션 대본 파일로도 저장

def ep2_v6():
    """나레이션판(대표 지시 12/13): 현장 목소리는 '감사하네요/감사하다네요'만, 나머지는 나레이션 대본 + 음악.
    1편 요약 → 목표·경로 바 → 브라이언트파크 → 타임스퀘어 → 7번가 교대 → 트리 → '그런데…' 감사(실제 목소리, 음악 멈춤) → 기차·칙필레."""
    BL = (650, 60, 300, 640); M = 0.0
    clips = [dict(src='IMG_5403.MOV', t0=2.0, t1=6.2, vol=M),                                   # 0
             dict(src='IMG_5401.MOV', t0=9.8, t1=12.9, vol=M, z=(1.0, 1.12)),                   # 1
             dict(src='IMG_5404.MOV', t0=0.3, t1=3.3, vol=M),                                   # 2
             dict(src='IMG_5409.MOV', t0=4.8, t1=7.6, vol=M, z=(1.1, 1.25), c=(0.5, 0.35)),     # 3
             dict(src='IMG_5407.MOV', t0=1.0, t1=4.0, vol=M),                                   # 4
             dict(src='IMG_5409.MOV', t0=24.0, t1=27.6, vol=M),                                 # 5
             dict(src='IMG_5411.MOV', t0=17.3, t1=20.0, vol=M),                                 # 6
             dict(src='IMG_3404.MOV', t0=2.0, t1=4.6, vol=M),                                   # 7
             dict(src='IMG_3405.MOV', t0=17.3, t1=21.2, vol=M, z=(1.0, 1.1)),                   # 8
             dict(src='IMG_3405.MOV', t0=46.0, t1=49.2, vol=M, z=(1.0, 1.1)),                   # 9
             dict(src='IMG_5408.MOV', t0=12.8, t1=16.5, vol=M, z=(1.0, 1.05), c=(0.4, 0.4)),    # 10
             dict(src='IMG_5408.MOV', t0=16.5, t1=20.3, z=(1.05, 1.1), c=(0.4, 0.4)),           # 11 실제 목소리
             dict(src='IMG_5408.MOV', t0=20.3, t1=24.6, z=(1.15, 1.7), c=(0.38, 0.38)),         # 12 실제 목소리
             dict(src='IMG_3407.MOV', t0=10.0, t1=14.0, vol=M, blur=BL),                        # 13
             dict(src='IMG_3407.MOV', t0=80.0, t1=83.2, vol=M, blur=(720, 120, 360, 720))]       # 14
    e = [0]
    for c in clips: e.append(e[-1] + c['t1'] - c['t0'])
    tot = e[-1]
    N = [(0, '지난 이야기. 기차를 놓친 우리는,', '택시 대신 걷기로 했다.'),
         (1, '짐은 카메라 두 대, 마이크 다섯 개,', '악기, 그리고 캐리어.'),
         (2, '새벽 1시 11분, 브라이언트 파크.', None),
         (3, '야경이 예쁘다는데…', '짐 때문에 잘 안 보인다.'),
         (4, '횡단보도 하나 건너고, 또 하나.', None),
         (5, '1시 14분, 타임스퀘어.', '이제 겨우 절반쯤.'),
         (6, '캐리어 바퀴 소리만', '새벽 거리에 울린다.'),
         (7, '팔이 떨어질 것 같으면, 교대.', None),
         (8, '1시 27분, 7번가.', '이 짐은 오늘 저녁 공연에 쓸 장비들.'),
         (9, '크리스마스 트리 앞에서,', '잠깐 숨 고르기.'),
         (10, '그런데, 그 길 위에서', '이런 말이 나왔다.'),
         (13, '1시 58분, 집으로 가는 기차.', '고생 끝의 보상은, 칙필레.'),
         (14, '메누하의 귀갓길, 끝.', None)]
    T = [dict(png=text_png('n6_hook', ['택시비 40불 아끼려고', ('짐 들고 맨해튼 횡단', YEL)], 380, size=76), a=0, b=e[1], fi=0.01),
         dict(png=label('n6', 2), a=e[1], b=tot - 3.2, fi=0.1, fo=0.01)]
    EP2_NAR.clear()
    for k, (ci, l1, l2) in enumerate(N):
        a, b = e[ci] + 0.15, e[ci + 1] - 0.1
        T.append(dict(png=nar(f'n6_n{k}', [l1] + ([l2] if l2 else []), y=1250), a=a, b=b))
        EP2_NAR.append((a, b, l1 + (' ' + l2 if l2 else '')))
    R = lambda n, pos, a, b: dict(png=route_png(n, pos), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('n6_r0', 0.0, e[1], e[2]),
          R('n6_r1', 1.0, e[2], e[5]),
          R('n6_r2', 2.0, e[5], e[7]),
          R('n6_r3', 2.5, e[7], e[10]),
          R('n6_r4', 3.0, e[13], e[14]),
          dict(png=text_png('n6_goal', ['목표: 펜스테이션'], 1520, size=50, font=FM, stroke=5, color=YEL), a=e[1] + 0.3, b=e[2]),
          dict(png=stamp_png('n6_t1', '새벽 1:11 · 브라이언트파크'), a=e[2], b=e[4]),
          dict(png=stamp_png('n6_t2', '새벽 1:14 · 타임스퀘어'), a=e[5], b=e[6]),
          dict(png=stamp_png('n6_t3', '새벽 1:27 · 7번가'), a=e[8], b=e[9]),
          dict(png=stamp_png('n6_t4', '새벽 1:58 · 집 가는 기차'), a=e[13], b=e[14]),
          dict(png=text_png('n6_p1', ['(짐 때문에 안 보임)'], 760, size=76, color=YEL), a=e[3] + 1.0, b=e[4]),
          dict(png=text_png('n6_p2', ['교대!'], 760, size=120, color=YEL), a=e[7] + 0.6, b=e[8]),
          dict(png=sub('n6_s8', '"뉴욕 야경도 보면서 걸어가고…"'), a=e[11] + 0.05, b=e[12]),
          dict(png=text_png('n6_s9', ['"감사하네요"'], 1250, size=96), a=e[12] + 0.05, b=e[12] + 1.85),
          dict(png=text_png('n6_s10', ['"감사하다네요"'], 1250, size=128, color=YEL), a=e[12] + 1.85, b=e[13]),
          dict(png=text_png('n6_end', [('다음 이야기도 팔로우하고 보기', YEL)], 1400, size=56), a=e[14] + 0.6, b=tot),
          dict(png=text_png('n6_brand', ['MENUHA ENSEMBLE'], 1500, size=40, font=FM, stroke=4), a=e[14] + 0.6, b=tot)]
    render('20261214_메누하_귀갓길 2편_v6_나레이션판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=0.0, vol=0.5, voice=1.0, mute=(e[11] - 0.2, e[13] - 0.1)))
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 대본.txt', 'w') as f:
        f.write('메누하 「귀갓길」 2편 나레이션 대본 (영상 v6 기준 타임코드)\n')
        f.write('톤: 차분하고 따뜻하게, 살짝 유머. 한 줄씩 끊어서. 감사 장면(실제 목소리)은 비워 둠.\n\n')
        for a, b, t in EP2_NAR:
            f.write(f'{a:5.1f}s ~ {b:5.1f}s  {t}\n')
        f.write(f'\n{e[11]:5.1f}s ~ {e[13]:5.1f}s  [나레이션 없음 · 현장 목소리] "뉴욕 야경도 보면서 걸어가고… 감사하네요 / 감사하다네요"\n')

def ep2_v7():
    """나레이션판 v7(대표 피드백 12/13: 감사 장면이 너무 뒤, 앞이 김): 34초, 감사 장면을 12~20초로.
    실제 촬영 순서도 브라이언트파크(1:11) → 감사(1:12) → 타임스퀘어(1:14) → 7번가(1:27) → 기차(1:58)."""
    BL = (650, 60, 300, 640); M = 0.0
    clips = [dict(src='IMG_5403.MOV', t0=2.0, t1=5.6, vol=M),                                   # 0 훅
             dict(src='IMG_5401.MOV', t0=10.2, t1=12.8, vol=M, z=(1.0, 1.12)),                  # 1 짐
             dict(src='IMG_5409.MOV', t0=4.8, t1=7.8, vol=M, z=(1.1, 1.25), c=(0.5, 0.35)),     # 2 브라이언트파크
             dict(src='IMG_5408.MOV', t0=13.4, t1=16.5, vol=M, z=(1.0, 1.05), c=(0.4, 0.4)),    # 3 그런데
             dict(src='IMG_5408.MOV', t0=16.5, t1=20.3, z=(1.05, 1.1), c=(0.4, 0.4)),           # 4 실제 목소리
             dict(src='IMG_5408.MOV', t0=20.3, t1=24.6, z=(1.15, 1.7), c=(0.38, 0.38)),         # 5 실제 목소리
             dict(src='IMG_5409.MOV', t0=24.0, t1=26.9, vol=M),                                 # 6 타임스퀘어
             dict(src='IMG_3404.MOV', t0=2.0, t1=4.5, vol=M),                                   # 7 교대
             dict(src='IMG_3405.MOV', t0=46.0, t1=49.0, vol=M, z=(1.0, 1.1)),                   # 8 트리
             dict(src='IMG_3407.MOV', t0=10.0, t1=13.9, vol=M, blur=BL),                        # 9 칙필레
             dict(src='IMG_3407.MOV', t0=80.0, t1=82.8, vol=M, blur=(720, 120, 360, 720))]       # 10 끝
    e = [0]
    for c in clips: e.append(e[-1] + c['t1'] - c['t0'])
    tot = e[-1]
    N = [(0, '기차를 놓친 우리,', '택시비 40불 대신 걷기로 했다.'),
         (1, '카메라 두 대, 마이크 다섯 개,', '악기에 캐리어까지.'),
         (2, '새벽 1시 11분, 브라이언트 파크.', '야경은… 짐 때문에 안 보인다.'),
         (3, '그런데, 그 길 위에서', '이런 말이 나왔다.'),
         (6, '1시 14분, 타임스퀘어.', '이제 겨우 절반.'),
         (7, '팔이 떨어질 것 같으면, 교대.', None),
         (8, '1시 27분, 7번가.', '트리 앞에서 잠깐 숨 고르기.'),
         (9, '1시 58분, 집 가는 기차.', '고생 끝의 보상은, 칙필레.'),
         (10, '메누하의 귀갓길, 끝.', None)]
    T = [dict(png=text_png('n7_hook', ['택시비 40불 아끼려고', ('짐 들고 맨해튼 횡단', YEL)], 380, size=76), a=0, b=e[1], fi=0.01),
         dict(png=label('n7', 2), a=e[1], b=tot - 2.8, fi=0.1, fo=0.01)]
    EP2_NAR.clear()
    for k, (ci, l1, l2) in enumerate(N):
        a, b = e[ci] + 0.12, e[ci + 1] - 0.08
        T.append(dict(png=nar(f'n7_n{k}', [l1] + ([l2] if l2 else []), y=1250), a=a, b=b))
        EP2_NAR.append((a, b, l1 + (' ' + l2 if l2 else '')))
    R = lambda n, pos, a, b: dict(png=route_png(n, pos), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('n7_r0', 0.0, e[1], e[2]), R('n7_r1', 1.0, e[2], e[4]), R('n7_r2', 2.0, e[6], e[7]),
          R('n7_r3', 2.5, e[7], e[9]), R('n7_r4', 3.0, e[9], e[10]),
          dict(png=stamp_png('n7_t1', '새벽 1:11 · 브라이언트파크'), a=e[2], b=e[3]),
          dict(png=stamp_png('n7_t2', '새벽 1:14 · 타임스퀘어'), a=e[6], b=e[7]),
          dict(png=stamp_png('n7_t3', '새벽 1:27 · 7번가'), a=e[8], b=e[9]),
          dict(png=stamp_png('n7_t4', '새벽 1:58 · 집 가는 기차'), a=e[9], b=e[10]),
          dict(png=text_png('n7_p2', ['교대!'], 760, size=120, color=YEL), a=e[7] + 0.5, b=e[8]),
          dict(png=sub('n7_s8', '"뉴욕 야경도 보면서 걸어가고…"'), a=e[4] + 0.05, b=e[5]),
          dict(png=text_png('n7_s9', ['"감사하네요"'], 1250, size=96), a=e[5] + 0.05, b=e[5] + 1.85),
          dict(png=text_png('n7_s10', ['"감사하다네요"'], 1250, size=128, color=YEL), a=e[5] + 1.85, b=e[6]),
          dict(png=text_png('n7_end', [('다음 이야기도 팔로우하고 보기', YEL)], 1400, size=56), a=e[10] + 0.4, b=tot),
          dict(png=text_png('n7_brand', ['MENUHA ENSEMBLE'], 1500, size=40, font=FM, stroke=4), a=e[10] + 0.4, b=tot)]
    render('20261214_메누하_귀갓길 2편_v7_나레이션판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=0.0, vol=0.5, voice=1.0, mute=(e[4] - 0.2, e[6] - 0.1)))
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 대본_v7.txt', 'w') as f:
        f.write('메누하 「귀갓길」 2편 나레이션 대본 (영상 v7 기준 타임코드, 34초)\n')
        f.write('톤: 차분하고 따뜻하게, 살짝 유머. 감사 장면(실제 목소리)은 비워 둠.\n\n')
        for a, b, t in EP2_NAR[:4]:
            f.write(f'{a:5.1f}s ~ {b:5.1f}s  {t}\n')
        f.write(f'{e[4]:5.1f}s ~ {e[6]:5.1f}s  [나레이션 없음 · 현장 목소리] "뉴욕 야경도 보면서 걸어가고… 감사하네요 / 감사하다네요"\n')
        for a, b, t in EP2_NAR[4:]:
            f.write(f'{a:5.1f}s ~ {b:5.1f}s  {t}\n')

def ep2_v8():
    """v8(대표 피드백 12/13): ① '감사하네요'=지혜 진심, '감사하다네요'=대표 농담(진짜?) ② 뉴욕 거리 다양하게 →
    거리 몽타주 두 번(그랜드센트럴·크라이슬러 → 42가 → 브라이언트파크 → 횡단보도 / 타임스퀘어 → 성탄 조명 건물 → 쇼윈도 → 7번가)."""
    BL = (650, 60, 300, 640); M = 0.0
    clips = [dict(src='IMG_5401.MOV', t0=4.5, t1=7.7, vol=M, z=(1.0, 1.1), c=(0.5, 0.3)),      # 0 훅: 그랜드센트럴+크라이슬러
             dict(src='IMG_5401.MOV', t0=10.2, t1=12.4, vol=M, z=(1.05, 1.15)),                 # 1 짐
             dict(src='IMG_5402.MOV', t0=1.0, t1=2.0, vol=M),                                   # 2 몽타주1
             dict(src='IMG_5403.MOV', t0=3.0, t1=4.0, vol=M),                                   # 3
             dict(src='IMG_5404.MOV', t0=0.5, t1=1.5, vol=M),                                   # 4
             dict(src='IMG_5407.MOV', t0=2.0, t1=3.0, vol=M),                                   # 5
             dict(src='IMG_5409.MOV', t0=4.8, t1=7.4, vol=M, z=(1.1, 1.25), c=(0.5, 0.35)),     # 6 셀카 브라이언트파크
             dict(src='IMG_5408.MOV', t0=13.6, t1=16.5, vol=M, z=(1.0, 1.05), c=(0.4, 0.4)),    # 7 리드
             dict(src='IMG_5408.MOV', t0=16.5, t1=20.3, z=(1.05, 1.12), c=(0.4, 0.4)),          # 8 실제 목소리
             dict(src='IMG_5408.MOV', t0=20.3, t1=24.6, z=(1.15, 1.6), c=(0.38, 0.38)),         # 9 실제 목소리
             dict(src='IMG_5409.MOV', t0=24.2, t1=25.6, vol=M),                                 # 10 몽타주2 타임스퀘어
             dict(src='IMG_5410.MOV', t0=2.0, t1=3.3, vol=M),                                   # 11 성탄 조명
             dict(src='IMG_5411.MOV', t0=17.5, t1=18.8, vol=M),                                 # 12 쇼윈도
             dict(src='IMG_3405.MOV', t0=9.0, t1=10.4, vol=M),                                  # 13 7번가
             dict(src='IMG_3404.MOV', t0=2.0, t1=4.5, vol=M),                                   # 14 교대
             dict(src='IMG_3405.MOV', t0=46.0, t1=48.8, vol=M, z=(1.0, 1.1)),                   # 15 트리
             dict(src='IMG_3407.MOV', t0=10.0, t1=13.9, vol=M, blur=BL),                        # 16 칙필레
             dict(src='IMG_3407.MOV', t0=80.0, t1=82.8, vol=M, blur=(720, 120, 360, 720))]       # 17 끝
    e = [0]
    for c in clips: e.append(e[-1] + c['t1'] - c['t0'])
    tot = e[-1]
    N = [((0, 0), '기차를 놓친 우리,', '택시비 40불 대신 걷기로 했다.'),
         ((1, 1), '카메라 두 대, 마이크 다섯 개,', '악기에 캐리어까지.'),
         ((2, 5), '그렇게 시작된', '새벽 1시, 뉴욕 횡단.'),
         ((6, 6), '브라이언트 파크. 야경은…', '짐 때문에 안 보인다.'),
         ((7, 7), '그 와중에,', '지혜는 진심이었다.'),
         ((10, 13), '타임스퀘어를 지나', '7번가까지.'),
         ((14, 14), '팔이 떨어질 것 같으면, 교대.', None),
         ((15, 15), '트리 앞에서', '잠깐 숨 고르기.'),
         ((16, 16), '1시 58분, 집 가는 기차.', '고생 끝의 보상은, 칙필레.'),
         ((17, 17), '메누하의 귀갓길, 끝.', None)]
    T = [dict(png=text_png('n8_hook', ['택시비 40불 아끼려고', ('짐 들고 맨해튼 횡단', YEL)], 380, size=76), a=0, b=e[1], fi=0.01),
         dict(png=label('n8', 2), a=e[1], b=tot - 2.8, fi=0.1, fo=0.01)]
    EP2_NAR.clear()
    for k, ((c0, c1), l1, l2) in enumerate(N):
        a, b = e[c0] + 0.12, e[c1 + 1] - 0.08
        T.append(dict(png=nar(f'n8_n{k}', [l1] + ([l2] if l2 else []), y=1250), a=a, b=b))
        EP2_NAR.append((a, b, l1 + (' ' + l2 if l2 else '')))
    R = lambda n, pos, a, b: dict(png=route_png(n, pos), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('n8_r0', 0.0, e[1], e[2]), R('n8_r05', 0.6, e[2], e[6]), R('n8_r1', 1.0, e[6], e[8]),
          R('n8_r2', 2.0, e[10], e[12]), R('n8_r25', 2.5, e[12], e[16]), R('n8_r3', 3.0, e[16], e[17]),
          dict(png=stamp_png('n8_t1', '새벽 1:11 · 브라이언트파크'), a=e[6], b=e[7]),
          dict(png=stamp_png('n8_t2', '새벽 1:14 · 타임스퀘어'), a=e[10], b=e[11]),
          dict(png=stamp_png('n8_t3', '새벽 1:27 · 7번가'), a=e[13], b=e[14]),
          dict(png=stamp_png('n8_t4', '새벽 1:58 · 집 가는 기차'), a=e[16], b=e[17]),
          dict(png=text_png('n8_p2', ['교대!'], 760, size=120, color=YEL), a=e[14] + 0.5, b=e[15]),
          dict(png=sub('n8_s8', '"뉴욕 야경도 보면서 걸어가고…"'), a=e[8] + 0.05, b=e[9]),
          dict(png=text_png('n8_s9', ['지혜: "감사하네요"'], 1250, size=92), a=e[9] + 0.05, b=e[9] + 1.85),
          dict(png=text_png('n8_s9b', ['(진심)'], 1370, size=60, font=FM, stroke=5), a=e[9] + 0.5, b=e[9] + 1.85),
          dict(png=text_png('n8_s10', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=e[9] + 1.85, b=e[10]),
          dict(png=text_png('n8_s10b', ['(…진짜요? ㅋㅋ)'], 1400, size=64, font=FM, stroke=5), a=e[9] + 2.5, b=e[10]),
          dict(png=text_png('n8_end', [('다음 이야기도 팔로우하고 보기', YEL)], 1400, size=56), a=e[17] + 0.4, b=tot),
          dict(png=text_png('n8_brand', ['MENUHA ENSEMBLE'], 1500, size=40, font=FM, stroke=4), a=e[17] + 0.4, b=tot)]
    render('20261214_메누하_귀갓길 2편_v8_나레이션판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=0.0, vol=0.5, voice=1.0, mute=(e[8] - 0.2, e[10] - 0.1)))
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 대본_v8_복사용.txt', 'w') as f:
        f.write('\n'.join(t for _, _, t in EP2_NAR) + '\n')
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 타임코드_v8.txt', 'w') as f:
        for a, b, t in EP2_NAR: f.write(f'{a:5.1f}s ~ {b:5.1f}s  {t}\n')
        f.write(f'{e[8]:5.1f}s ~ {e[10]:5.1f}s  [현장 목소리]\n')

def ep2_v9():
    """v9 = v8 + 마케팅 데스크 의견(12/13): 첫 3초에 '감사하다네요' 1초 미리보기 → 되감기, '40불' 노랑, 약 35~37초."""
    BL = (650, 60, 300, 640); M = 0.0
    clips = [dict(src='IMG_5408.MOV', t0=22.05, t1=23.25, z=(1.45, 1.6), c=(0.38, 0.38)),      # 0 미리보기(실제 목소리)
             dict(src='IMG_5408.MOV', t0=13.0, t1=23.2, vol=M, rev=12.0, z=(1.2, 1.2), c=(0.38, 0.38)),  # 1 되감기
             dict(src='IMG_5401.MOV', t0=4.8, t1=7.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.3)),       # 2 그랜드센트럴+크라이슬러
             dict(src='IMG_5401.MOV', t0=10.3, t1=12.3, vol=M, z=(1.05, 1.15)),                 # 3 짐
             dict(src='IMG_5402.MOV', t0=1.0, t1=1.8, vol=M),                                   # 4 몽타주1
             dict(src='IMG_5403.MOV', t0=3.0, t1=3.8, vol=M),                                   # 5
             dict(src='IMG_5404.MOV', t0=0.5, t1=1.3, vol=M),                                   # 6
             dict(src='IMG_5407.MOV', t0=2.0, t1=2.8, vol=M),                                   # 7
             dict(src='IMG_5409.MOV', t0=4.9, t1=7.3, vol=M, z=(1.1, 1.25), c=(0.5, 0.35)),     # 8 브라이언트파크 셀카
             dict(src='IMG_5408.MOV', t0=14.0, t1=16.5, vol=M, z=(1.0, 1.05), c=(0.4, 0.4)),    # 9 리드
             dict(src='IMG_5408.MOV', t0=16.5, t1=20.3, z=(1.05, 1.12), c=(0.4, 0.4)),          # 10 실제 목소리
             dict(src='IMG_5408.MOV', t0=20.3, t1=24.6, z=(1.15, 1.6), c=(0.38, 0.38)),         # 11 실제 목소리
             dict(src='IMG_5409.MOV', t0=24.2, t1=25.2, vol=M),                                 # 12 몽타주2
             dict(src='IMG_5410.MOV', t0=2.0, t1=3.0, vol=M),                                   # 13
             dict(src='IMG_5411.MOV', t0=17.5, t1=18.5, vol=M),                                 # 14
             dict(src='IMG_3405.MOV', t0=9.0, t1=10.0, vol=M),                                  # 15
             dict(src='IMG_3404.MOV', t0=2.0, t1=4.2, vol=M),                                   # 16 교대
             dict(src='IMG_3405.MOV', t0=46.0, t1=48.4, vol=M, z=(1.0, 1.1)),                   # 17 트리
             dict(src='IMG_3407.MOV', t0=10.0, t1=13.6, vol=M, blur=BL),                        # 18 칙필레
             dict(src='IMG_3407.MOV', t0=80.0, t1=82.6, vol=M, blur=(720, 120, 360, 720))]       # 19 끝
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', 1))
    tot = e[-1]
    N = [((2, 2), '기차를 놓친 우리,', '택시비 40불 대신 걷기로 했다.'),
         ((3, 3), '카메라 두 대, 마이크 다섯 개,', '악기에 캐리어까지.'),
         ((4, 7), '그렇게 시작된', '새벽 1시, 뉴욕 횡단.'),
         ((8, 8), '브라이언트 파크. 야경은…', '짐 때문에 안 보인다.'),
         ((9, 9), '그 와중에,', '지혜는 진심이었다.'),
         ((12, 15), '타임스퀘어를 지나', '7번가까지.'),
         ((16, 16), '팔이 떨어질 것 같으면, 교대.', None),
         ((17, 17), '트리 앞에서', '잠깐 숨 고르기.'),
         ((18, 18), '1시 58분, 집 가는 기차.', '고생 끝의 보상은, 칙필레.'),
         ((19, 19), '메누하의 귀갓길, 끝.', None)]
    T = [dict(png=text_png('n9_tease', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('n9_rw', ['◀◀  15분 전'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('n9_hook', [('택시비 40불', YEL), '아끼려고 짐 들고 맨해튼 횡단'], 380, size=72), a=e[2], b=e[3]),
         dict(png=label('n9', 2), a=e[3], b=tot - 2.6, fi=0.1, fo=0.01)]
    EP2_NAR.clear()
    for k, ((c0, c1), l1, l2) in enumerate(N):
        a, b = e[c0] + 0.1, e[c1 + 1] - 0.08
        T.append(dict(png=nar(f'n9_n{k}', [l1] + ([l2] if l2 else []), y=1250), a=a, b=b))
        EP2_NAR.append((a, b, l1 + (' ' + l2 if l2 else '')))
    R = lambda n, pos, a, b: dict(png=route_png(n, pos), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('n9_r0', 0.0, e[3], e[4]), R('n9_r05', 0.6, e[4], e[8]), R('n9_r1', 1.0, e[8], e[10]),
          R('n9_r2', 2.0, e[12], e[14]), R('n9_r25', 2.5, e[14], e[18]), R('n9_r3', 3.0, e[18], e[19]),
          dict(png=stamp_png('n9_t1', '새벽 1:11 · 브라이언트파크'), a=e[8], b=e[9]),
          dict(png=stamp_png('n9_t2', '새벽 1:14 · 타임스퀘어'), a=e[12], b=e[13]),
          dict(png=stamp_png('n9_t3', '새벽 1:27 · 7번가'), a=e[15], b=e[16]),
          dict(png=stamp_png('n9_t4', '새벽 1:58 · 집 가는 기차'), a=e[18], b=e[19]),
          dict(png=text_png('n9_p2', ['교대!'], 760, size=120, color=YEL), a=e[16] + 0.5, b=e[17]),
          dict(png=sub('n9_s8', '"뉴욕 야경도 보면서 걸어가고…"'), a=e[10] + 0.05, b=e[11]),
          dict(png=text_png('n9_s9', ['지혜: "감사하네요"'], 1250, size=92), a=e[11] + 0.05, b=e[11] + 1.85),
          dict(png=text_png('n9_s9b', ['(진심)'], 1370, size=60, font=FM, stroke=5), a=e[11] + 0.5, b=e[11] + 1.85),
          dict(png=text_png('n9_s10', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=e[11] + 1.85, b=e[12]),
          dict(png=text_png('n9_s10b', ['(…진짜요? ㅋㅋ)'], 1400, size=64, font=FM, stroke=5), a=e[11] + 2.5, b=e[12]),
          dict(png=text_png('n9_end', [('다음 이야기도 팔로우하고 보기', YEL)], 1400, size=56), a=e[19] + 0.4, b=tot),
          dict(png=text_png('n9_brand', ['MENUHA ENSEMBLE'], 1500, size=40, font=FM, stroke=4), a=e[19] + 0.4, b=tot)]
    render('20261214_메누하_귀갓길 2편_v9_나레이션판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[10] - 0.2, e[12] - 0.1)))
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 대본_v9_복사용.txt', 'w') as f:
        f.write('\n'.join(t for _, _, t in EP2_NAR) + '\n')
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 타임코드_v9.txt', 'w') as f:
        for a, b, t in EP2_NAR: f.write(f'{a:5.1f}s ~ {b:5.1f}s  {t}\n')
        f.write(f'{e[10]:5.1f}s ~ {e[12]:5.1f}s  [현장 목소리]\n')

def ep2_v10():
    """v9 = v8 + 마케팅 데스크 의견(12/13): 첫 3초에 '감사하다네요' 1초 미리보기 → 되감기, '40불' 노랑, 약 35~37초."""
    BL = (650, 60, 300, 640); M = 0.0
    clips = [dict(src='IMG_5408.MOV', t0=22.85, t1=24.1, z=(1.45, 1.6), c=(0.38, 0.38)),      # 0 미리보기(실제 목소리)
             dict(src='IMG_5408.MOV', t0=13.0, t1=23.2, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.2, 1.2), c=(0.38, 0.38)),  # 1 되감기
             dict(src='IMG_5401.MOV', t0=4.8, t1=7.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.3)),       # 2 그랜드센트럴+크라이슬러
             dict(src='IMG_5401.MOV', t0=10.3, t1=12.3, vol=M, z=(1.05, 1.15)),                 # 3 짐
             dict(src='IMG_5402.MOV', t0=1.0, t1=1.8, vol=M),                                   # 4 몽타주1
             dict(src='IMG_5403.MOV', t0=3.0, t1=3.8, vol=M),                                   # 5
             dict(src='IMG_5404.MOV', t0=0.5, t1=1.3, vol=M),                                   # 6
             dict(src='IMG_5407.MOV', t0=2.0, t1=2.8, vol=M),                                   # 7
             dict(src='IMG_5409.MOV', t0=4.9, t1=7.3, vol=M, z=(1.1, 1.25), c=(0.5, 0.35)),     # 8 브라이언트파크 셀카
             dict(src='IMG_5408.MOV', t0=14.0, t1=16.5, vol=M, z=(1.0, 1.05), c=(0.4, 0.4)),    # 9 리드
             dict(src='IMG_5408.MOV', t0=16.5, t1=20.3, z=(1.05, 1.12), c=(0.4, 0.4)),          # 10 실제 목소리
             dict(src='IMG_5408.MOV', t0=20.3, t1=24.6, z=(1.15, 1.6), c=(0.38, 0.38)),         # 11 실제 목소리
             dict(src='IMG_5409.MOV', t0=24.2, t1=25.2, vol=M),                                 # 12 몽타주2
             dict(src='IMG_5410.MOV', t0=2.0, t1=3.0, vol=M),                                   # 13
             dict(src='IMG_5411.MOV', t0=17.5, t1=18.5, vol=M),                                 # 14
             dict(src='IMG_3405.MOV', t0=9.0, t1=10.0, vol=M),                                  # 15
             dict(src='IMG_3404.MOV', t0=2.0, t1=4.2, vol=M),                                   # 16 교대
             dict(src='IMG_3405.MOV', t0=46.0, t1=48.4, vol=M, z=(1.0, 1.1)),                   # 17 트리
             dict(src='IMG_3407.MOV', t0=10.0, t1=13.6, vol=M, blur=BL),                        # 18 칙필레
             dict(src='IMG_3407.MOV', t0=80.0, t1=82.6, vol=M, blur=(720, 120, 360, 720))]       # 19 끝
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', 1))
    tot = e[-1]
    N = [((2, 2), '택시비 40불 앞에서,', '이들은 걷기를 택했다.'),
         ((3, 3), '카메라 두 대, 마이크 다섯 개, 악기, 캐리어.', '…이사 가는 걸까?'),
         ((4, 7), '새벽 1시의 뉴욕. 이 시간에 이 짐을 끄는 건,', '이들뿐이다.'),
         ((8, 8), '브라이언트 파크.', '야경 감상은… 걸으면서 하기로 한다.'),
         ((9, 9), '그런데 놀랍게도,', '이 상황에서 감사가 나온다.'),
         ((12, 15), '타임스퀘어를 지나 7번가.', '아직도 걷는 중이다.'),
         ((16, 16), '팔이 한계에 다다르면… 교대.', None),
         ((17, 17), '트리 앞에서 잠시 휴식.', '물론, 아주 잠깐.'),
         ((18, 18), '1시 58분, 마침내 기차.', '고생 끝의 보상은… 칙필레.'),
         ((19, 19), '이들의 귀갓길은,', '이렇게 끝났다.')]
    T = [dict(png=text_png('n10_tease', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('n10_rw', ['◀◀  15분 전'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('n10_hook', [('택시비 40불', YEL), '아끼려고 짐 들고 맨해튼 횡단'], 380, size=72), a=e[2], b=e[3]),
         dict(png=label('n10', 2), a=e[3], b=tot - 2.6, fi=0.1, fo=0.01)]
    EP2_NAR.clear()
    for k, ((c0, c1), l1, l2) in enumerate(N):
        a, b = e[c0] + 0.1, e[c1 + 1] - 0.08
        T.append(dict(png=nar(f'n10_n{k}', [l1] + ([l2] if l2 else []), y=1250), a=a, b=b))
        EP2_NAR.append((a, b, l1 + (' ' + l2 if l2 else '')))
    R = lambda n, pos, a, b: dict(png=route_png(n, pos), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('n10_r0', 0.0, e[3], e[4]), R('n10_r05', 0.6, e[4], e[8]), R('n10_r1', 1.0, e[8], e[10]),
          R('n10_r2', 2.0, e[12], e[14]), R('n10_r25', 2.5, e[14], e[18]), R('n10_r3', 3.0, e[18], e[19]),
          dict(png=stamp_png('n10_t1', '새벽 1:11 · 브라이언트파크'), a=e[8], b=e[9]),
          dict(png=stamp_png('n10_t2', '새벽 1:14 · 타임스퀘어'), a=e[12], b=e[13]),
          dict(png=stamp_png('n10_t3', '새벽 1:27 · 7번가'), a=e[15], b=e[16]),
          dict(png=stamp_png('n10_t4', '새벽 1:58 · 집 가는 기차'), a=e[18], b=e[19]),
          dict(png=text_png('n10_p2', ['교대!'], 760, size=120, color=YEL), a=e[16] + 0.5, b=e[17]),
          dict(png=sub('n10_s8', '"뉴욕 야경도 보면서 걸어가고…"'), a=e[10] + 0.05, b=e[11]),
          dict(png=text_png('n10_s9', ['지혜: "감사하네요"'], 1250, size=92), a=e[11] + 0.05, b=e[11] + 2.5),
          dict(png=text_png('n10_s9b', ['(진심)'], 1370, size=60, font=FM, stroke=5), a=e[11] + 0.5, b=e[11] + 2.5),
          dict(png=text_png('n10_s10', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=e[11] + 2.5, b=e[12]),
          dict(png=text_png('n10_s10b', ['(…진짜요? ㅋㅋ)'], 1400, size=64, font=FM, stroke=5), a=e[11] + 2.9, b=e[12]),
          dict(png=text_png('n10_end', [('다음 이야기도 팔로우하고 보기', YEL)], 1400, size=56), a=e[19] + 0.4, b=tot),
          dict(png=text_png('n10_brand', ['MENUHA ENSEMBLE'], 1500, size=40, font=FM, stroke=4), a=e[19] + 0.4, b=tot)]
    render('20261214_메누하_귀갓길 2편_v10_나레이션판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[10] - 0.2, e[12] - 0.1)))
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 대본_v10_복사용.txt', 'w') as f:
        f.write('\n'.join(t for _, _, t in EP2_NAR) + '\n')
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 타임코드_v10.txt', 'w') as f:
        for a, b, t in EP2_NAR: f.write(f'{a:5.1f}s ~ {b:5.1f}s  {t}\n')
        f.write(f'{e[10]:5.1f}s ~ {e[12]:5.1f}s  [현장 목소리]\n')

def ep2_v11():
    """v9 = v8 + 마케팅 데스크 의견(12/13): 첫 3초에 '감사하다네요' 1초 미리보기 → 되감기, '40불' 노랑, 약 35~37초."""
    BL = (650, 60, 300, 640); M = 0.0
    clips = [dict(src='IMG_5408.MOV', t0=22.85, t1=24.1, z=(1.45, 1.6), c=(0.38, 0.38)),      # 0 미리보기(실제 목소리)
             dict(src='IMG_5408.MOV', t0=13.0, t1=23.2, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.2, 1.2), c=(0.38, 0.38)),  # 1 되감기
             dict(src='IMG_5401.MOV', t0=4.8, t1=7.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.3)),       # 2 그랜드센트럴+크라이슬러
             dict(src='IMG_5401.MOV', t0=10.3, t1=12.3, vol=M, z=(1.05, 1.15)),                 # 3 짐
             dict(src='IMG_5402.MOV', t0=1.0, t1=1.8, vol=M),                                   # 4 몽타주1
             dict(src='IMG_5403.MOV', t0=3.0, t1=3.8, vol=M),                                   # 5
             dict(src='IMG_5404.MOV', t0=0.5, t1=1.3, vol=M),                                   # 6
             dict(src='IMG_5407.MOV', t0=2.0, t1=2.8, vol=M),                                   # 7
             dict(src='IMG_5409.MOV', t0=4.9, t1=7.3, vol=M, z=(1.1, 1.25), c=(0.5, 0.35)),     # 8 브라이언트파크 셀카
             dict(src='IMG_5408.MOV', t0=14.0, t1=16.5, vol=M, z=(1.0, 1.05), c=(0.4, 0.4)),    # 9 리드
             dict(src='IMG_5408.MOV', t0=16.5, t1=20.3, z=(1.05, 1.12), c=(0.4, 0.4)),          # 10 실제 목소리
             dict(src='IMG_5408.MOV', t0=20.3, t1=24.6, z=(1.15, 1.6), c=(0.38, 0.38)),         # 11 실제 목소리
             dict(src='IMG_5409.MOV', t0=24.2, t1=25.2, vol=M),                                 # 12 몽타주2
             dict(src='IMG_5410.MOV', t0=2.0, t1=3.0, vol=M),                                   # 13
             dict(src='IMG_5411.MOV', t0=17.5, t1=18.5, vol=M),                                 # 14
             dict(src='IMG_3405.MOV', t0=9.0, t1=10.0, vol=M),                                  # 15
             dict(src='IMG_3404.MOV', t0=2.0, t1=4.2, vol=M),                                   # 16 교대
             dict(src='IMG_3405.MOV', t0=46.0, t1=48.4, vol=M, z=(1.0, 1.1)),                   # 17 트리
             dict(src='IMG_3407.MOV', t0=10.0, t1=13.6, vol=M, blur=BL),                        # 18 칙필레
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_3416.MOV', t0=1.0, t1=1.9, vol=M, z=(1.05, 1.15)),                # 19 3편 예고: 낮 연습
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_3427.MOV', t0=6.8, t1=7.7, vol=M, z=(1.15, 1.25), c=(0.6, 0.6)),   # 20 리허설
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_8599.MOV', t0=2.5, t1=3.9, vol=M, z=(1.0, 1.08)),                  # 21 만석 객석
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_8600.MOV', t0=7.7, t1=9.5, vol=M)]                                  # 22 배우 렌즈 미소
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', 1))
    tot = e[-1]
    N = [((2, 2), '택시비 40불 앞에서,', '이들은 걷기를 택했다.'),
         ((3, 3), '카메라 두 대, 마이크 다섯 개, 악기, 캐리어.', '…이사 가는 걸까?'),
         ((4, 7), '새벽 1시의 뉴욕. 이 시간에 이 짐을 끄는 건,', '이들뿐이다.'),
         ((8, 8), '브라이언트 파크.', '야경 감상은… 걸으면서 하기로 한다.'),
         ((9, 9), '그런데 놀랍게도,', '이 상황에서 감사가 나온다.'),
         ((12, 15), '타임스퀘어를 지나 7번가.', '아직도 걷는 중이다.'),
         ((16, 16), '팔이 한계에 다다르면… 교대.', None),
         ((17, 17), '트리 앞에서 잠시 휴식.', '물론, 아주 잠깐.'),
         ((18, 18), '1시 58분, 마침내 기차.', '고생 끝의 보상은… 칙필레.'),
         ((19, 21), '그런데 이 사람들,', '오늘 밤이 공연이다.')]
    T = [dict(png=text_png('n11_tease', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('n11_rw', ['◀◀  15분 전'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('n11_hook', [('택시비 40불', YEL), '아끼려고 짐 들고 맨해튼 횡단'], 380, size=72), a=e[2], b=e[3]),
         dict(png=label('n11', 2), a=e[3], b=e[19], fi=0.1, fo=0.01)]
    EP2_NAR.clear()
    for k, ((c0, c1), l1, l2) in enumerate(N):
        a, b = e[c0] + 0.1, e[c1 + 1] - 0.08
        T.append(dict(png=nar(f'n11_n{k}', [l1] + ([l2] if l2 else []), y=1250), a=a, b=b))
        EP2_NAR.append((a, b, l1 + (' ' + l2 if l2 else '')))
    R = lambda n, pos, a, b: dict(png=route_png(n, pos), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('n11_r0', 0.0, e[3], e[4]), R('n11_r05', 0.6, e[4], e[8]), R('n11_r1', 1.0, e[8], e[10]),
          R('n11_r2', 2.0, e[12], e[14]), R('n11_r25', 2.5, e[14], e[18]), R('n11_r3', 3.0, e[18], e[19]),
          dict(png=stamp_png('n11_t1', '새벽 1:11 · 브라이언트파크'), a=e[8], b=e[9]),
          dict(png=stamp_png('n11_t2', '새벽 1:14 · 타임스퀘어'), a=e[12], b=e[13]),
          dict(png=stamp_png('n11_t3', '새벽 1:27 · 7번가'), a=e[15], b=e[16]),
          dict(png=stamp_png('n11_t4', '새벽 1:58 · 집 가는 기차'), a=e[18], b=e[19]),
          dict(png=text_png('n11_p2', ['교대!'], 760, size=120, color=YEL), a=e[16] + 0.5, b=e[17]),
          dict(png=sub('n11_s8', '"뉴욕 야경도 보면서 걸어가고…"'), a=e[10] + 0.05, b=e[11]),
          dict(png=text_png('n11_s9', ['지혜: "감사하네요"'], 1250, size=92), a=e[11] + 0.05, b=e[11] + 2.5),
          dict(png=text_png('n11_s9b', ['(진심)'], 1370, size=60, font=FM, stroke=5), a=e[11] + 0.5, b=e[11] + 2.5),
          dict(png=text_png('n11_s10', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=e[11] + 2.5, b=e[12]),
          dict(png=text_png('n11_s10b', ['(…진짜요? ㅋㅋ)'], 1400, size=64, font=FM, stroke=5), a=e[11] + 2.9, b=e[12]),
          dict(png=text_png('n11_nx', [('3편 · 공연 당일', YEL)], 290, size=60, box=True), a=e[19], b=tot, fi=0.08),
          dict(png=stamp_png('n11_t5', '그날 낮 12:39'), a=e[19], b=e[20]),
          dict(png=stamp_png('n11_t6', '그날 밤 · 공연장'), a=e[21], b=e[22]),
          dict(png=text_png('n11_end', [('3편 이어보기 · 팔로우', YEL)], 1400, size=60), a=e[22] + 0.3, b=tot),
          dict(png=text_png('n11_brand', ['MENUHA ENSEMBLE'], 1500, size=40, font=FM, stroke=4), a=e[22] + 0.3, b=tot)]
    render('20261214_메누하_귀갓길 2편_v11_나레이션판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[10] - 0.2, e[12] - 0.1)))
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 대본_v11_복사용.txt', 'w') as f:
        f.write('\n'.join(t for _, _, t in EP2_NAR) + '\n')
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 타임코드_v11.txt', 'w') as f:
        for a, b, t in EP2_NAR: f.write(f'{a:5.1f}s ~ {b:5.1f}s  {t}\n')
        f.write(f'{e[10]:5.1f}s ~ {e[12]:5.1f}s  [현장 목소리]\n')

def ep2_v12():
    """v9 = v8 + 마케팅 데스크 의견(12/13): 첫 3초에 '감사하다네요' 1초 미리보기 → 되감기, '40불' 노랑, 약 35~37초."""
    BL = (650, 60, 300, 640); M = 0.0
    clips = [dict(src='IMG_5408.MOV', t0=22.85, t1=24.1, z=(1.45, 1.6), c=(0.38, 0.38)),      # 0 미리보기(실제 목소리)
             dict(src='IMG_5408.MOV', t0=13.0, t1=23.2, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.2, 1.2), c=(0.38, 0.38)),  # 1 되감기
             dict(src='IMG_5401.MOV', t0=4.8, t1=7.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.3)),       # 2 그랜드센트럴+크라이슬러
             dict(src='IMG_5401.MOV', t0=10.3, t1=12.3, vol=M, z=(1.05, 1.15)),                 # 3 짐
             dict(src='IMG_5402.MOV', t0=1.0, t1=1.8, vol=M),                                   # 4 몽타주1
             dict(src='IMG_5403.MOV', t0=3.0, t1=3.8, vol=M),                                   # 5
             dict(src='IMG_5404.MOV', t0=0.5, t1=1.3, vol=M),                                   # 6
             dict(src='IMG_5407.MOV', t0=2.0, t1=2.8, vol=M),                                   # 7
             dict(src='IMG_5409.MOV', t0=4.9, t1=7.3, vol=M, z=(1.1, 1.25), c=(0.5, 0.35)),     # 8 브라이언트파크 셀카
             dict(src='IMG_5408.MOV', t0=14.0, t1=16.5, vol=M, z=(1.0, 1.05), c=(0.4, 0.4)),    # 9 리드
             dict(src='IMG_5408.MOV', t0=16.5, t1=20.3, z=(1.05, 1.12), c=(0.4, 0.4)),          # 10 실제 목소리
             dict(src='IMG_5408.MOV', t0=20.3, t1=24.6, z=(1.15, 1.6), c=(0.38, 0.38)),         # 11 실제 목소리
             dict(src='IMG_5409.MOV', t0=24.2, t1=25.2, vol=M),                                 # 12 몽타주2
             dict(src='IMG_5410.MOV', t0=2.0, t1=3.0, vol=M),                                   # 13
             dict(src='IMG_5411.MOV', t0=17.5, t1=18.5, vol=M),                                 # 14
             dict(src='IMG_3405.MOV', t0=9.0, t1=10.0, vol=M),                                  # 15
             dict(src='IMG_3404.MOV', t0=2.0, t1=4.2, vol=M),                                   # 16 교대
             dict(src='IMG_3405.MOV', t0=46.0, t1=48.4, vol=M, z=(1.0, 1.1)),                   # 17 트리
             dict(src='IMG_3407.MOV', t0=10.0, t1=13.6, vol=M, blur=BL),                        # 18 칙필레
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_3416.MOV', t0=1.0, t1=1.9, vol=M, z=(1.05, 1.15)),                # 19 3편 예고: 낮 연습
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_3427.MOV', t0=6.8, t1=7.7, vol=M, z=(1.15, 1.25), c=(0.6, 0.6)),   # 20 리허설
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_8599.MOV', t0=2.5, t1=3.9, vol=M, z=(1.0, 1.08)),                  # 21 만석 객석
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_8600.MOV', t0=7.7, t1=9.5, vol=M)]                                  # 22 배우 렌즈 미소
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', 1))
    tot = e[-1]
    N = [((2, 2), '택시비 40불 앞에서,', '이들은 걷기를 택했다.'),
         ((3, 3), '카메라 두 대, 마이크 다섯 개, 악기, 캐리어.', '…이사 가는 걸까?'),
         ((4, 7), '새벽 1시의 뉴욕. 이 시간에 이 짐을 끄는 건,', '이들뿐이다.'),
         ((8, 8), '브라이언트 파크.', '야경 감상은… 걸으면서 하기로 한다.'),
         ((9, 9), '그런데 놀랍게도,', '이 상황에서 감사가 나온다.'),
         ((12, 15), '타임스퀘어를 지나 7번가.', '아직도 걷는 중이다.'),
         ((16, 16), '팔이 한계에 다다르면… 교대.', None),
         ((17, 17), '트리 앞에서 잠시 휴식.', '물론, 아주 잠깐.'),
         ((18, 18), '1시 58분, 마침내 기차.', '고생 끝의 보상은… 칙필레.'),
         ((19, 21), '그런데 이 사람들,', '오늘 밤이 공연이다.')]
    T = [dict(png=text_png('n12_tease', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('n12_rw', ['◀◀  15분 전'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('n12_hook', [('택시비 40불', YEL), '아끼려고 짐 들고 맨해튼 횡단'], 380, size=72), a=e[2], b=e[3]),
         dict(png=label('n12', 2), a=e[3], b=e[19], fi=0.1, fo=0.01)]
    EP2_NAR.clear()
    for k, ((c0, c1), l1, l2) in enumerate(N):
        a, b = e[c0] + 0.1, e[c1 + 1] - 0.08
        T.append(dict(png=nar(f'n12_n{k}', [l1] + ([l2] if l2 else []), y=1250), a=a, b=b))
        EP2_NAR.append((a, b, l1 + (' ' + l2 if l2 else '')))
    R = lambda n, pos, a, b: dict(png=route_png(n, pos), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('n12_r0', 0.0, e[3], e[4]), R('n12_r05', 0.6, e[4], e[8]), R('n12_r1', 1.0, e[8], e[10]),
          R('n12_r2', 2.0, e[12], e[14]), R('n12_r25', 2.5, e[14], e[18]), R('n12_r3', 3.0, e[18], e[19]),
          dict(png=stamp_png('n12_t1', '새벽 1:11 · 브라이언트파크'), a=e[8], b=e[9]),
          dict(png=stamp_png('n12_t2', '새벽 1:14 · 타임스퀘어'), a=e[12], b=e[13]),
          dict(png=stamp_png('n12_t3', '새벽 1:27 · 7번가'), a=e[15], b=e[16]),
          dict(png=stamp_png('n12_t4', '새벽 1:58 · 집 가는 기차'), a=e[18], b=e[19]),
          dict(png=text_png('n12_p2', ['교대!'], 760, size=120, color=YEL), a=e[16] + 0.5, b=e[17]),
          dict(png=sub('n12_s8', '"뉴욕 야경도 보면서 걸어가고…"'), a=e[10] + 0.05, b=e[11]),
          dict(png=text_png('n12_s9', ['지혜: "감사하네요"'], 1250, size=92), a=e[11] + 0.05, b=e[11] + 2.5),
          dict(png=text_png('n12_s9b', ['(진심)'], 1370, size=60, font=FM, stroke=5), a=e[11] + 0.5, b=e[11] + 2.5),
          dict(png=text_png('n12_s10', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=e[11] + 2.5, b=e[12]),
          dict(png=text_png('n12_s10b', ['(…진짜요? ㅋㅋ)'], 1400, size=64, font=FM, stroke=5), a=e[11] + 2.9, b=e[12]),
          dict(png=text_png('n12_nx', [('3편 · 공연 당일', YEL)], 290, size=60, box=True), a=e[19], b=tot, fi=0.08),
          dict(png=stamp_png('n12_t5', '그날 낮 12:39'), a=e[19], b=e[20]),
          dict(png=stamp_png('n12_t6', '그날 밤 · 공연장'), a=e[21], b=e[22]),
          dict(png=text_png('n12_end', [('팔로우하고 3편 보기', YEL)], 1080, size=84), a=e[19] + 0.15, b=tot, fi=0.1),
          dict(png=text_png('n12_brand', ['MENUHA ENSEMBLE'], 1450, size=40, font=FM, stroke=4), a=e[22] + 0.3, b=tot)]
    render('20261214_메누하_귀갓길 2편_v12_나레이션판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[10] - 0.2, e[12] - 0.1)))
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 대본_v12_복사용.txt', 'w') as f:
        f.write('\n'.join(t for _, _, t in EP2_NAR) + '\n')
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 타임코드_v12.txt', 'w') as f:
        for a, b, t in EP2_NAR: f.write(f'{a:5.1f}s ~ {b:5.1f}s  {t}\n')
        f.write(f'{e[10]:5.1f}s ~ {e[12]:5.1f}s  [현장 목소리]\n')

def mix_narration(src, narpos, dst):
    """완성 영상에 나레이션을 얹음: 나레이션 구간만 음악·현장음을 줄이고 전체 -14 LUFS."""
    ins = ['-i', src]
    for pth, _ in narpos: ins += ['-i', pth]
    fc = []
    for k, (_, st) in enumerate(narpos):
        fc.append(f"[{k+1}:a]loudnorm=I=-16:TP=-2,aformat=sample_rates=48000:channel_layouts=stereo,adelay={int(st*1000)}:all=1[n{k}]")
    fc.append(''.join(f'[n{k}]' for k in range(len(narpos))) + f"amix=inputs={len(narpos)}:normalize=0,apad,asplit=2[nv][nk]")
    fc.append("[0:a]aformat=sample_rates=48000:channel_layouts=stereo[base];[base][nk]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=400[duck]")
    fc.append("[duck][nv]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=disabled[ao]")
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '0:v', '-map', '[ao]',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-ac', '2', '-movflags', '+faststart', dst], capture_output=True, text=True)
    print('mix', 'OK' if r.returncode == 0 else r.stderr[-1500:])

def ep2_v13():
    """v9 = v8 + 마케팅 데스크 의견(12/13): 첫 3초에 '감사하다네요' 1초 미리보기 → 되감기, '40불' 노랑, 약 35~37초."""
    BL = (650, 60, 300, 640); M = 0.0
    clips = [dict(src='IMG_5408.MOV', t0=22.85, t1=24.1, z=(1.45, 1.6), c=(0.38, 0.38)),      # 0 미리보기(실제 목소리)
             dict(src='IMG_5408.MOV', t0=13.0, t1=23.2, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.2, 1.2), c=(0.38, 0.38)),  # 1 되감기
             dict(src='IMG_5401.MOV', t0=4.8, t1=7.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.3)),       # 2 그랜드센트럴+크라이슬러
             dict(src='IMG_5401.MOV', t0=10.3, t1=12.3, vol=M, z=(1.05, 1.15)),                 # 3 짐
             dict(src='IMG_5402.MOV', t0=1.0, t1=1.8, vol=M),                                   # 4 몽타주1
             dict(src='IMG_5403.MOV', t0=3.0, t1=3.8, vol=M),                                   # 5
             dict(src='IMG_5404.MOV', t0=0.5, t1=1.3, vol=M),                                   # 6
             dict(src='IMG_5407.MOV', t0=2.0, t1=2.8, vol=M),                                   # 7
             dict(src='IMG_5409.MOV', t0=4.9, t1=7.3, vol=M, z=(1.1, 1.25), c=(0.5, 0.35)),     # 8 브라이언트파크 셀카
             dict(src='IMG_5408.MOV', t0=14.0, t1=16.5, vol=M, z=(1.0, 1.05), c=(0.4, 0.4)),    # 9 리드
             dict(src='IMG_5408.MOV', t0=16.5, t1=20.3, z=(1.05, 1.12), c=(0.4, 0.4)),          # 10 실제 목소리
             dict(src='IMG_5408.MOV', t0=20.3, t1=24.6, z=(1.15, 1.6), c=(0.38, 0.38)),         # 11 실제 목소리
             dict(src='IMG_5409.MOV', t0=24.2, t1=25.2, vol=M),                                 # 12 몽타주2
             dict(src='IMG_5410.MOV', t0=2.0, t1=3.0, vol=M),                                   # 13
             dict(src='IMG_5411.MOV', t0=17.5, t1=18.5, vol=M),                                 # 14
             dict(src='IMG_3405.MOV', t0=9.0, t1=10.0, vol=M),                                  # 15
             dict(src='IMG_3404.MOV', t0=2.0, t1=4.2, vol=M),                                   # 16 교대
             dict(src='IMG_3405.MOV', t0=46.0, t1=48.4, vol=M, z=(1.0, 1.1)),                   # 17 트리
             dict(src='IMG_3407.MOV', t0=10.0, t1=13.6, vol=M, blur=BL),                        # 18 칙필레
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_3416.MOV', t0=1.0, t1=1.9, vol=M, z=(1.05, 1.15)),                # 19 3편 예고: 낮 연습
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_3427.MOV', t0=6.8, t1=7.7, vol=M, z=(1.15, 1.25), c=(0.6, 0.6)),   # 20 리허설
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_8599.MOV', t0=2.5, t1=3.9, vol=M, z=(1.0, 1.08)),                  # 21 만석 객석
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_8600.MOV', t0=7.7, t1=9.5, vol=M)]                                  # 22 배우 렌즈 미소
    # v13: 대표 나레이션 녹음(1.12배속)에 맞춰 각 장면 길이를 늘림
    import json
    NARW = SC + 'nar/'
    LD = [float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', NARW + f'L{k}.wav'],
                               capture_output=True, text=True).stdout) for k in range(10)]
    SLOTS = [(2, 2), (3, 3), (4, 7), (8, 8), (9, 9), (12, 15), (16, 16), (17, 17), (18, 18), (19, 21)]
    def srclen(c):
        return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', os.path.join(RAW, c['src'])],
                                    capture_output=True, text=True).stdout)
    for k, (c0, c1) in enumerate(SLOTS):
        cur = sum(clips[j]['t1'] - clips[j]['t0'] for j in range(c0, c1 + 1))
        need = LD[k] + 0.4 - cur
        if need <= 0: continue
        for j in range(c0, c1 + 1):
            c = clips[j]; L = c['t1'] - c['t0']; nl = L + need * L / cur
            nxt = clips[j + 1] if j + 1 < len(clips) else None
            contiguous = nxt is not None and nxt['src'] == c['src'] and abs(nxt['t0'] - c['t1']) < 0.05
            if not contiguous and c['t0'] + nl <= srclen(c) - 0.05: c['t1'] = c['t0'] + nl
            else: c['t0'] = max(0.0, c['t1'] - nl)
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', 1))
    tot = e[-1]
    N = [((2, 2), '택시비 40불 앞에서,', '이들은 걷기를 택했다.'),
         ((3, 3), '카메라 두 대, 마이크 다섯 개, 악기, 캐리어.', '…이사 가는 걸까?'),
         ((4, 7), '새벽 1시의 뉴욕. 이 시간에 이 짐을 끄는 건,', '이들뿐이다.'),
         ((8, 8), '브라이언트 파크.', '야경 감상은… 걸으면서 하기로 한다.'),
         ((9, 9), '그런데 놀랍게도,', '이 상황에서 감사가 나온다.'),
         ((12, 15), '타임스퀘어를 지나 7번가.', '아직도 걷는 중이다.'),
         ((16, 16), '팔이 한계에 다다르면… 교대.', None),
         ((17, 17), '트리 앞에서 잠시 휴식.', '물론, 아주 잠깐.'),
         ((18, 18), '1시 58분, 마침내 기차.', '고생 끝의 보상은… 칙필레.'),
         ((19, 21), '그런데 이 사람들,', '오늘 밤이 공연이다.')]
    T = [dict(png=text_png('n13_tease', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('n13_rw', ['◀◀  15분 전'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('n13_hook', [('택시비 40불', YEL), '아끼려고 짐 들고 맨해튼 횡단'], 380, size=72), a=e[2], b=e[3]),
         dict(png=label('n13', 2), a=e[3], b=e[19], fi=0.1, fo=0.01)]
    EP2_NAR.clear(); NARPOS = []
    for k, ((c0, c1), l1, l2) in enumerate(N):
        a, b = e[c0] + 0.1, e[c1 + 1] - 0.08
        NARPOS.append((NARW + f'L{k}.wav', a + 0.02))
        T.append(dict(png=nar(f'n13_n{k}', [l1] + ([l2] if l2 else []), y=1250), a=a, b=b))
        EP2_NAR.append((a, b, l1 + (' ' + l2 if l2 else '')))
    R = lambda n, pos, a, b: dict(png=route_png(n, pos), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('n13_r0', 0.0, e[3], e[4]), R('n13_r05', 0.6, e[4], e[8]), R('n13_r1', 1.0, e[8], e[10]),
          R('n13_r2', 2.0, e[12], e[14]), R('n13_r25', 2.5, e[14], e[18]), R('n13_r3', 3.0, e[18], e[19]),
          dict(png=stamp_png('n13_t1', '새벽 1:11 · 브라이언트파크'), a=e[8], b=e[9]),
          dict(png=stamp_png('n13_t2', '새벽 1:14 · 타임스퀘어'), a=e[12], b=e[13]),
          dict(png=stamp_png('n13_t3', '새벽 1:27 · 7번가'), a=e[15], b=e[16]),
          dict(png=stamp_png('n13_t4', '새벽 1:58 · 집 가는 기차'), a=e[18], b=e[19]),
          dict(png=text_png('n13_p2', ['교대!'], 760, size=120, color=YEL), a=e[16] + 0.5, b=e[17]),
          dict(png=sub('n13_s8', '"뉴욕 야경도 보면서 걸어가고…"'), a=e[10] + 0.05, b=e[11]),
          dict(png=text_png('n13_s9', ['지혜: "감사하네요"'], 1250, size=92), a=e[11] + 0.05, b=e[11] + 2.5),
          dict(png=text_png('n13_s9b', ['(진심)'], 1370, size=60, font=FM, stroke=5), a=e[11] + 0.5, b=e[11] + 2.5),
          dict(png=text_png('n13_s10', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=e[11] + 2.5, b=e[12]),
          dict(png=text_png('n13_s10b', ['(…진짜요? ㅋㅋ)'], 1400, size=64, font=FM, stroke=5), a=e[11] + 2.9, b=e[12]),
          dict(png=text_png('n13_nx', [('3편 · 공연 당일', YEL)], 290, size=60, box=True), a=e[19], b=tot, fi=0.08),
          dict(png=stamp_png('n13_t5', '그날 낮 12:39'), a=e[19], b=e[20]),
          dict(png=stamp_png('n13_t6', '그날 밤 · 공연장'), a=e[21], b=e[22]),
          dict(png=text_png('n13_end', [('팔로우하고 3편 보기', YEL)], 1080, size=84), a=e[19] + 0.15, b=tot, fi=0.1),
          dict(png=text_png('n13_brand', ['MENUHA ENSEMBLE'], 1450, size=40, font=FM, stroke=4), a=e[22] + 0.3, b=tot)]
    render('20261214_메누하_귀갓길 2편_v13_나레이션판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[10] - 0.2, e[12] - 0.1)))
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 대본_v13_복사용.txt', 'w') as f:
        f.write('\n'.join(t for _, _, t in EP2_NAR) + '\n')
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 타임코드_v13.txt', 'w') as f:
        for a, b, t in EP2_NAR: f.write(f'{a:5.1f}s ~ {b:5.1f}s  {t}\n')
        f.write(f'{e[10]:5.1f}s ~ {e[12]:5.1f}s  [현장 목소리]\n')
    with open(OUT + 'v13_narpos.json', 'w') as f: json.dump(NARPOS, f)
    mix_narration(OUT + '20261214_메누하_귀갓길 2편_v13_나레이션판.mp4', NARPOS, OUT + '20261214_메누하_귀갓길 2편_v13_완성.mp4')


def ep2_v14():
    """v9 = v8 + 마케팅 데스크 의견(12/13): 첫 3초에 '감사하다네요' 1초 미리보기 → 되감기, '40불' 노랑, 약 35~37초."""
    BL = (650, 60, 300, 640); M = 0.0
    clips = [dict(src='IMG_5408.MOV', t0=22.85, t1=24.1, z=(1.45, 1.6), c=(0.38, 0.38)),      # 0 미리보기(실제 목소리)
             dict(src='IMG_5408.MOV', t0=13.0, t1=23.2, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.2, 1.2), c=(0.38, 0.38)),  # 1 되감기
             dict(src='IMG_5401.MOV', t0=4.8, t1=7.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.3)),       # 2 그랜드센트럴+크라이슬러
             dict(src='IMG_5401.MOV', t0=10.3, t1=12.3, vol=M, z=(1.05, 1.15)),                 # 3 짐
             dict(src='IMG_5402.MOV', t0=1.0, t1=1.8, vol=M),                                   # 4 몽타주1
             dict(src='IMG_5403.MOV', t0=3.0, t1=3.8, vol=M),                                   # 5
             dict(src='IMG_5404.MOV', t0=0.5, t1=1.3, vol=M),                                   # 6
             dict(src='IMG_5407.MOV', t0=2.0, t1=2.8, vol=M),                                   # 7
             dict(src='IMG_5409.MOV', t0=4.9, t1=7.3, vol=M, z=(1.1, 1.25), c=(0.5, 0.35)),     # 8 브라이언트파크 셀카
             dict(src='IMG_5408.MOV', t0=14.0, t1=16.5, vol=M, z=(1.0, 1.05), c=(0.4, 0.4)),    # 9 리드
             dict(src='IMG_5408.MOV', t0=16.5, t1=20.3, z=(1.05, 1.12), c=(0.4, 0.4)),          # 10 실제 목소리
             dict(src='IMG_5408.MOV', t0=20.3, t1=24.6, z=(1.15, 1.6), c=(0.38, 0.38)),         # 11 실제 목소리
             dict(src='IMG_5409.MOV', t0=24.2, t1=25.2, vol=M),                                 # 12 몽타주2
             dict(src='IMG_5410.MOV', t0=2.0, t1=3.0, vol=M),                                   # 13
             dict(src='IMG_5411.MOV', t0=17.5, t1=18.5, vol=M),                                 # 14
             dict(src='IMG_3405.MOV', t0=9.0, t1=10.0, vol=M),                                  # 15
             dict(src='IMG_3404.MOV', t0=2.0, t1=4.2, vol=M),                                   # 16 교대
             dict(src='IMG_3405.MOV', t0=46.0, t1=48.4, vol=M, z=(1.0, 1.1)),                   # 17 트리
             dict(src='IMG_3407.MOV', t0=10.0, t1=13.6, vol=M, blur=BL),                        # 18 칙필레
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_3416.MOV', t0=1.0, t1=1.9, vol=M, z=(1.05, 1.15)),                # 19 3편 예고: 낮 연습
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_3427.MOV', t0=6.8, t1=7.7, vol=M, z=(1.15, 1.25), c=(0.6, 0.6)),   # 20 리허설
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_8599.MOV', t0=2.5, t1=3.9, vol=M, z=(1.0, 1.08)),                  # 21 만석 객석
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_8600.MOV', t0=7.7, t1=9.5, vol=M)]                                  # 22 배우 렌즈 미소
    # v13: 대표 나레이션 녹음(1.12배속)에 맞춰 각 장면 길이를 늘림
    import json
    NARW = SC + 'nar14/'
    LD = [float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', NARW + f'L{k}.wav'],
                               capture_output=True, text=True).stdout) for k in range(9)]
    SLOTS = [(2, 2), (3, 3), (4, 7), (8, 9), (12, 15), (16, 16), (17, 17), (18, 18), (19, 21)]
    def srclen(c):
        return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', os.path.join(RAW, c['src'])],
                                    capture_output=True, text=True).stdout)
    for k, (c0, c1) in enumerate(SLOTS):
        cur = sum(clips[j]['t1'] - clips[j]['t0'] for j in range(c0, c1 + 1))
        need = LD[k] + 0.4 - cur
        if need <= 0: continue
        for j in range(c0, c1 + 1):
            c = clips[j]; L = c['t1'] - c['t0']; nl = L + need * L / cur
            nxt = clips[j + 1] if j + 1 < len(clips) else None
            contiguous = nxt is not None and nxt['src'] == c['src'] and abs(nxt['t0'] - c['t1']) < 0.05
            if not contiguous and c['t0'] + nl <= srclen(c) - 0.05: c['t1'] = c['t0'] + nl
            else: c['t0'] = max(0.0, c['t1'] - nl)
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', 1))
    tot = e[-1]
    N = [((2, 2), '택시비 40불 앞에서,', '이들은 걷기를 택했다.'),
         ((3, 3), '카메라 두 대, 마이크 다섯 개, 악기, 캐리어.', '…이사 가는 걸까?'),
         ((4, 7), '새벽 1시의 뉴욕. 이 시간에 이 짐을 끄는 건,', '이들뿐이다.'),
         ((8, 9), '브라이언트 파크. 그런데 놀랍게도,', '이 상황에서 감사가 나온다.'),
         ((12, 15), '타임스퀘어를 지나 7번가.', '아직도 걷는 중이다.'),
         ((16, 16), '팔이 한계에 다다르면… 교대.', None),
         ((17, 17), '트리 앞에서 잠시 휴식.', None),
         ((18, 18), '1시 58분, 마침내 기차.', '고생 끝의 보상은… 칙필레.'),
         ((19, 21), '그런데 이 사람들,', '오늘 밤이 공연이다.')]
    T = [dict(png=text_png('n14_tease', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('n14_rw', ['◀◀  15분 전'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('n14_hook', [('택시비 40불', YEL), '아끼려고 짐 들고 맨해튼 횡단'], 380, size=72), a=e[2], b=e[3]),
         dict(png=label('n14', 2), a=e[3], b=e[19], fi=0.1, fo=0.01)]
    EP2_NAR.clear(); NARPOS = []
    for k, ((c0, c1), l1, l2) in enumerate(N):
        a, b = e[c0] + 0.1, e[c1 + 1] - 0.08
        NARPOS.append((NARW + f'L{k}.wav', a + 0.02))
        T.append(dict(png=nar(f'n14_n{k}', [l1] + ([l2] if l2 else []), y=1250), a=a, b=b))
        EP2_NAR.append((a, b, l1 + (' ' + l2 if l2 else '')))
    R = lambda n, pos, a, b: dict(png=route_png(n, pos), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('n14_r0', 0.0, e[3], e[4]), R('n14_r05', 0.6, e[4], e[8]), R('n14_r1', 1.0, e[8], e[10]),
          R('n14_r2', 2.0, e[12], e[14]), R('n14_r25', 2.5, e[14], e[18]), R('n14_r3', 3.0, e[18], e[19]),
          dict(png=stamp_png('n14_t1', '새벽 1:11 · 브라이언트파크'), a=e[8], b=e[9]),
          dict(png=stamp_png('n14_t2', '새벽 1:14 · 타임스퀘어'), a=e[12], b=e[13]),
          dict(png=stamp_png('n14_t3', '새벽 1:27 · 7번가'), a=e[15], b=e[16]),
          dict(png=stamp_png('n14_t4', '새벽 1:58 · 집 가는 기차'), a=e[18], b=e[19]),
          dict(png=text_png('n14_p2', ['교대!'], 760, size=120, color=YEL), a=e[16] + 0.5, b=e[17]),
          dict(png=sub('n14_s8', '"뉴욕 야경도 보면서 걸어가고…"'), a=e[10] + 0.05, b=e[11]),
          dict(png=text_png('n14_s9', ['지혜: "감사하네요"'], 1250, size=92), a=e[11] + 0.05, b=e[11] + 2.5),
          dict(png=text_png('n14_s9b', ['(진심)'], 1370, size=60, font=FM, stroke=5), a=e[11] + 0.5, b=e[11] + 2.5),
          dict(png=text_png('n14_s10', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=e[11] + 2.5, b=e[12]),
          dict(png=text_png('n14_s10b', ['(안 믿음ㅋㅋ)'], 1400, size=64, font=FM, stroke=5), a=e[11] + 2.9, b=e[12]),
          dict(png=text_png('n14_nx', [('3편 · 공연 당일', YEL)], 290, size=60, box=True), a=e[19], b=tot, fi=0.08),
          dict(png=stamp_png('n14_t5', '그날 낮 12:39'), a=e[19], b=e[20]),
          dict(png=stamp_png('n14_t6', '그날 밤 · 공연장'), a=e[21], b=e[22]),
          dict(png=text_png('n14_end', [('팔로우하고 3편 보기', YEL)], 1080, size=84), a=e[19] + 0.15, b=tot, fi=0.1),
          dict(png=text_png('n14_brand', ['MENUHA ENSEMBLE'], 1450, size=40, font=FM, stroke=4), a=e[22] + 0.3, b=tot)]
    render('20261214_메누하_귀갓길 2편_v14_나레이션판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[10] - 0.2, e[12] - 0.1)))
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 대본_v14_복사용.txt', 'w') as f:
        f.write('\n'.join(t for _, _, t in EP2_NAR) + '\n')
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 타임코드_v14.txt', 'w') as f:
        for a, b, t in EP2_NAR: f.write(f'{a:5.1f}s ~ {b:5.1f}s  {t}\n')
        f.write(f'{e[10]:5.1f}s ~ {e[12]:5.1f}s  [현장 목소리]\n')
    with open(OUT + 'v14_narpos.json', 'w') as f: json.dump(NARPOS, f)
    mix_narration(OUT + '20261214_메누하_귀갓길 2편_v14_나레이션판.mp4', NARPOS, OUT + '20261214_메누하_귀갓길 2편_v14_완성.mp4')


def ep2_v15():
    """v9 = v8 + 마케팅 데스크 의견(12/13): 첫 3초에 '감사하다네요' 1초 미리보기 → 되감기, '40불' 노랑, 약 35~37초."""
    BL = (650, 60, 300, 640); M = 0.0
    clips = [dict(src='IMG_5408.MOV', t0=22.85, t1=24.1, z=(1.45, 1.6), c=(0.38, 0.38)),      # 0 미리보기(실제 목소리)
             dict(src='IMG_5408.MOV', t0=13.0, t1=23.2, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.2, 1.2), c=(0.38, 0.38)),  # 1 되감기
             dict(src='IMG_5401.MOV', t0=4.8, t1=7.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.3)),       # 2 그랜드센트럴+크라이슬러
             dict(src='IMG_5401.MOV', t0=10.3, t1=12.3, vol=M, z=(1.05, 1.15)),                 # 3 짐
             dict(src='IMG_5402.MOV', t0=1.0, t1=1.8, vol=M),                                   # 4 몽타주1
             dict(src='IMG_5403.MOV', t0=3.0, t1=3.8, vol=M),                                   # 5
             dict(src='IMG_5404.MOV', t0=0.5, t1=1.3, vol=M),                                   # 6
             dict(src='IMG_5407.MOV', t0=2.0, t1=2.8, vol=M),                                   # 7
             dict(src='IMG_5409.MOV', t0=4.9, t1=7.3, vol=M, z=(1.1, 1.25), c=(0.5, 0.35)),     # 8 브라이언트파크 셀카
             dict(src='IMG_5408.MOV', t0=14.0, t1=16.5, vol=M, z=(1.0, 1.05), c=(0.4, 0.4)),    # 9 리드
             dict(src='IMG_5408.MOV', t0=16.5, t1=20.3, z=(1.05, 1.12), c=(0.4, 0.4)),          # 10 실제 목소리
             dict(src='IMG_5408.MOV', t0=20.3, t1=24.3, z=(1.15, 1.6), c=(0.38, 0.38)),         # 11 실제 목소리
             dict(src='IMG_5409.MOV', t0=24.2, t1=25.2, vol=M),                                 # 12 몽타주2
             dict(src='IMG_5410.MOV', t0=2.0, t1=3.0, vol=M),                                   # 13
             dict(src='IMG_5411.MOV', t0=17.5, t1=18.5, vol=M),                                 # 14
             dict(src='IMG_3405.MOV', t0=9.0, t1=10.0, vol=M),                                  # 15
             dict(src='IMG_3404.MOV', t0=2.0, t1=4.2, vol=M),                                   # 16 교대
             dict(src='IMG_3405.MOV', t0=46.0, t1=48.4, vol=M, z=(1.0, 1.1)),                   # 17 트리
             dict(src='IMG_3407.MOV', t0=10.0, t1=13.6, vol=M, blur=BL),                        # 18 칙필레
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_3416.MOV', t0=1.0, t1=1.9, vol=M, z=(1.05, 1.15)),                # 19 3편 예고: 낮 연습
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_3427.MOV', t0=6.8, t1=7.7, vol=M, z=(1.15, 1.25), c=(0.6, 0.6)),   # 20 리허설
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_8599.MOV', t0=2.5, t1=3.9, vol=M, z=(1.0, 1.08)),                  # 21 만석 객석
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_8600.MOV', t0=7.7, t1=9.5, vol=M)]                                  # 22 배우 렌즈 미소
    # v13: 대표 나레이션 녹음(1.12배속)에 맞춰 각 장면 길이를 늘림
    import json
    NARW = SC + 'nar15/'
    LD = [float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', NARW + f'L{k}.wav'],
                               capture_output=True, text=True).stdout) for k in range(9)]
    SLOTS = [(2, 2), (3, 3), (4, 7), (8, 9), (12, 15), (16, 16), (17, 17), (18, 18), (19, 21)]
    def srclen(c):
        return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', os.path.join(RAW, c['src'])],
                                    capture_output=True, text=True).stdout)
    for k, (c0, c1) in enumerate(SLOTS):
        cur = sum(clips[j]['t1'] - clips[j]['t0'] for j in range(c0, c1 + 1))
        need = LD[k] + 0.3 - cur
        if need < 0:   # v15: 나레이션보다 긴 장면은 줄임(컷당 최소 0.7초)
            for j in range(c0, c1 + 1):
                c = clips[j]; L = c['t1'] - c['t0']; nl = max(0.7, L + need * L / cur)
                nxt = clips[j + 1] if j + 1 < len(clips) else None
                contiguous = nxt is not None and nxt['src'] == c['src'] and abs(nxt['t0'] - c['t1']) < 0.05
                if contiguous: c['t0'] = c['t1'] - nl
                else: c['t1'] = c['t0'] + nl
            continue
        for j in range(c0, c1 + 1):
            c = clips[j]; L = c['t1'] - c['t0']; nl = L + need * L / cur
            nxt = clips[j + 1] if j + 1 < len(clips) else None
            contiguous = nxt is not None and nxt['src'] == c['src'] and abs(nxt['t0'] - c['t1']) < 0.05
            if not contiguous and c['t0'] + nl <= srclen(c) - 0.05: c['t1'] = c['t0'] + nl
            else: c['t0'] = max(0.0, c['t1'] - nl)
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', 1))
    tot = e[-1]
    N = [((2, 2), '택시비 40불 앞에서,', '이들은 걷기를 택했다.'),
         ((3, 3), '카메라 두 대, 마이크 다섯 개, 악기, 캐리어.', '…이사 가는 걸까?'),
         ((4, 7), '새벽 1시의 뉴욕. 이 시간에 이 짐을 끄는 건,', '이들뿐이다.'),
         ((8, 9), '브라이언트 파크. 그런데 놀랍게도,', '이 상황에서 감사가 나온다.'),
         ((12, 15), '타임스퀘어를 지나 7번가.', '아직도 걷는 중이다.'),
         ((16, 16), '팔이 한계에 다다르면… 교대.', None),
         ((17, 17), '트리 앞에서 잠시 휴식.', None),
         ((18, 18), '1시 58분, 마침내 기차.', '고생 끝의 보상은… 칙필레.'),
         ((19, 21), '그런데 이 사람들,', '오늘 밤이 공연이다.')]
    T = [dict(png=text_png('n15_tease', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('n15_rw', ['◀◀  15분 전'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('n15_hook', [('택시비 40불', YEL), '아끼려고 짐 들고 맨해튼 횡단'], 380, size=72), a=e[2], b=e[3]),
         dict(png=label('n15', 2), a=e[3], b=e[19], fi=0.1, fo=0.01)]
    EP2_NAR.clear(); NARPOS = []
    for k, ((c0, c1), l1, l2) in enumerate(N):
        a, b = e[c0] + 0.1, e[c1 + 1] - 0.08
        NARPOS.append((NARW + f'L{k}.wav', a + 0.02))
        T.append(dict(png=nar(f'n15_n{k}', [l1] + ([l2] if l2 else []), y=1250), a=a, b=b))
        EP2_NAR.append((a, b, l1 + (' ' + l2 if l2 else '')))
    R = lambda n, pos, a, b: dict(png=route_png(n, pos), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('n15_r0', 0.0, e[3], e[4]), R('n15_r05', 0.6, e[4], e[8]), R('n15_r1', 1.0, e[8], e[10]),
          R('n15_r2', 2.0, e[12], e[14]), R('n15_r25', 2.5, e[14], e[18]), R('n15_r3', 3.0, e[18], e[19]),
          dict(png=stamp_png('n15_t1', '새벽 1:11 · 브라이언트파크'), a=e[8], b=e[9]),
          dict(png=stamp_png('n15_t2', '새벽 1:14 · 타임스퀘어'), a=e[12], b=e[13]),
          dict(png=stamp_png('n15_t3', '새벽 1:27 · 7번가'), a=e[15], b=e[16]),
          dict(png=stamp_png('n15_t4', '새벽 1:58 · 집 가는 기차'), a=e[18], b=e[19]),
          dict(png=text_png('n15_p2', ['교대!'], 760, size=120, color=YEL), a=e[16] + 0.5, b=e[17]),
          dict(png=sub('n15_s8', '"뉴욕 야경도 보면서 걸어가고…"'), a=e[10] + 0.05, b=e[11]),
          dict(png=text_png('n15_s9', ['지혜: "감사하네요"'], 1250, size=92), a=e[11] + 0.05, b=e[11] + 2.5),
          dict(png=text_png('n15_s9b', ['(진심)'], 1370, size=60, font=FM, stroke=5), a=e[11] + 0.5, b=e[11] + 2.5),
          dict(png=text_png('n15_s10', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=e[11] + 2.5, b=e[12]),
          dict(png=text_png('n15_s10b', ['(안 믿음ㅋㅋ)'], 1400, size=64, font=FM, stroke=5), a=e[11] + 2.9, b=e[12]),
          dict(png=text_png('n15_nx', [('3편 · 공연 당일', YEL)], 290, size=60, box=True), a=e[19], b=tot, fi=0.08),
          dict(png=stamp_png('n15_t5', '그날 낮 12:39'), a=e[19], b=e[20]),
          dict(png=stamp_png('n15_t6', '그날 밤 · 공연장'), a=e[21], b=e[22]),
          dict(png=text_png('n15_end', [('팔로우하고 3편 보기', YEL)], 1080, size=84), a=e[19] + 0.15, b=tot, fi=0.1),
          dict(png=text_png('n15_brand', ['MENUHA ENSEMBLE'], 1450, size=40, font=FM, stroke=4), a=e[22] + 0.3, b=tot)]
    render('20261214_메누하_귀갓길 2편_v15_나레이션판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[10] - 0.2, e[12] - 0.1)))
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 대본_v15_복사용.txt', 'w') as f:
        f.write('\n'.join(t for _, _, t in EP2_NAR) + '\n')
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 타임코드_v15.txt', 'w') as f:
        for a, b, t in EP2_NAR: f.write(f'{a:5.1f}s ~ {b:5.1f}s  {t}\n')
        f.write(f'{e[10]:5.1f}s ~ {e[12]:5.1f}s  [현장 목소리]\n')
    with open(OUT + 'v14_narpos.json', 'w') as f: json.dump(NARPOS, f)
    mix_narration(OUT + '20261214_메누하_귀갓길 2편_v15_나레이션판.mp4', NARPOS, OUT + '20261214_메누하_귀갓길 2편_v15_완성.mp4')


def ep2_v16():
    """v9 = v8 + 마케팅 데스크 의견(12/13): 첫 3초에 '감사하다네요' 1초 미리보기 → 되감기, '40불' 노랑, 약 35~37초."""
    BL = (650, 60, 300, 640); M = 0.0
    clips = [dict(src='IMG_5408.MOV', t0=22.85, t1=24.1, z=(1.45, 1.6), c=(0.38, 0.38)),      # 0 미리보기(실제 목소리)
             dict(src='IMG_5408.MOV', t0=13.0, t1=23.2, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.2, 1.2), c=(0.38, 0.38)),  # 1 되감기
             dict(src='IMG_5401.MOV', t0=4.8, t1=7.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.3)),       # 2 그랜드센트럴+크라이슬러
             dict(src='IMG_5401.MOV', t0=10.3, t1=12.3, vol=M, z=(1.05, 1.15)),                 # 3 짐
             dict(src='IMG_5402.MOV', t0=1.0, t1=1.8, vol=M),                                   # 4 몽타주1
             dict(src='IMG_5403.MOV', t0=3.0, t1=3.8, vol=M),                                   # 5
             dict(src='IMG_5404.MOV', t0=0.5, t1=1.3, vol=M),                                   # 6
             dict(src='IMG_5407.MOV', t0=2.0, t1=2.8, vol=M),                                   # 7
             dict(src='IMG_5409.MOV', t0=4.9, t1=7.3, vol=M, z=(1.1, 1.25), c=(0.5, 0.35)),     # 8 브라이언트파크 셀카
             dict(src='IMG_5408.MOV', t0=14.0, t1=16.5, vol=M, z=(1.0, 1.05), c=(0.4, 0.4)),    # 9 리드
             dict(src='IMG_5408.MOV', t0=16.5, t1=20.3, z=(1.05, 1.12), c=(0.4, 0.4)),          # 10 실제 목소리
             dict(src='IMG_5408.MOV', t0=20.3, t1=24.3, z=(1.15, 1.6), c=(0.38, 0.38)),         # 11 실제 목소리
             dict(src='IMG_5409.MOV', t0=24.2, t1=25.2, vol=M),                                 # 12 몽타주2
             dict(src='IMG_5410.MOV', t0=2.0, t1=3.0, vol=M),                                   # 13
             dict(src='IMG_5411.MOV', t0=17.5, t1=18.5, vol=M),                                 # 14
             dict(src='IMG_3405.MOV', t0=9.0, t1=10.0, vol=M),                                  # 15
             dict(src='IMG_3404.MOV', t0=2.0, t1=4.2, vol=M),                                   # 16 교대
             dict(src='IMG_3405.MOV', t0=46.0, t1=48.4, vol=M, z=(1.0, 1.1)),                   # 17 트리
             dict(src='IMG_3407.MOV', t0=10.0, t1=13.6, vol=M, blur=BL),                        # 18 칙필레
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_3416.MOV', t0=1.0, t1=1.9, vol=M, z=(1.05, 1.15)),                # 19 3편 예고: 낮 연습
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_3427.MOV', t0=6.8, t1=7.7, vol=M, z=(1.15, 1.25), c=(0.6, 0.6)),   # 20 리허설
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_8599.MOV', t0=2.5, t1=3.9, vol=M, z=(1.0, 1.08)),                  # 21 만석 객석
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_8600.MOV', t0=7.7, t1=9.5, vol=M)]                                  # 22 배우 렌즈 미소
    # v13: 대표 나레이션 녹음(1.12배속)에 맞춰 각 장면 길이를 늘림
    import json
    NARW = SC + 'nar16/'
    LD = [float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', NARW + f'L{k}.wav'],
                               capture_output=True, text=True).stdout) for k in range(9)]
    SLOTS = [(2, 2), (3, 3), (4, 7), (8, 9), (12, 15), (16, 16), (17, 17), (18, 18), (19, 21)]
    def srclen(c):
        return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', os.path.join(RAW, c['src'])],
                                    capture_output=True, text=True).stdout)
    for k, (c0, c1) in enumerate(SLOTS):
        cur = sum(clips[j]['t1'] - clips[j]['t0'] for j in range(c0, c1 + 1))
        need = LD[k] + 0.3 - cur
        if need < 0:   # v15: 나레이션보다 긴 장면은 줄임(컷당 최소 0.7초)
            for j in range(c0, c1 + 1):
                c = clips[j]; L = c['t1'] - c['t0']; nl = max(0.7, L + need * L / cur)
                nxt = clips[j + 1] if j + 1 < len(clips) else None
                contiguous = nxt is not None and nxt['src'] == c['src'] and abs(nxt['t0'] - c['t1']) < 0.05
                if contiguous: c['t0'] = c['t1'] - nl
                else: c['t1'] = c['t0'] + nl
            continue
        for j in range(c0, c1 + 1):
            c = clips[j]; L = c['t1'] - c['t0']; nl = L + need * L / cur
            nxt = clips[j + 1] if j + 1 < len(clips) else None
            contiguous = nxt is not None and nxt['src'] == c['src'] and abs(nxt['t0'] - c['t1']) < 0.05
            if not contiguous and c['t0'] + nl <= srclen(c) - 0.05: c['t1'] = c['t0'] + nl
            else: c['t0'] = max(0.0, c['t1'] - nl)
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', 1))
    tot = e[-1]
    N = [((2, 2), '택시비 40불 앞에서,', '이들은 걷기를 택했다.'),
         ((3, 3), '카메라 두 대, 마이크 다섯 개, 악기, 캐리어.', '…이사 가는 걸까?'),
         ((4, 7), '새벽 1시의 뉴욕. 이 시간에 이 짐을 끄는 건,', '이들뿐이다.'),
         ((8, 9), '브라이언트 파크. 그런데 놀랍게도,', '이 상황에서 감사가 나온다.'),
         ((12, 15), '타임스퀘어를 지나 7번가.', '아직도 걷는 중이다.'),
         ((16, 16), '팔이 한계에 다다르면… 교대.', None),
         ((17, 17), '트리를 지나.', None),
         ((18, 18), '1시 58분, 마침내 기차.', '고생 끝의 보상은… 칙필레.'),
         ((19, 21), '그런데 이 사람들,', '오늘 밤이 공연이다.')]
    T = [dict(png=text_png('n16_tease', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('n16_rw', ['◀◀  15분 전'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('n16_hook', [('택시비 40불', YEL), '아끼려고 짐 들고 맨해튼 횡단'], 380, size=72), a=e[2], b=e[3]),
         dict(png=label('n16', 2), a=e[3], b=e[19], fi=0.1, fo=0.01)]
    EP2_NAR.clear(); NARPOS = []
    for k, ((c0, c1), l1, l2) in enumerate(N):
        a, b = e[c0] + 0.1, e[c1 + 1] - 0.08
        NARPOS.append((NARW + f'L{k}.wav', a + 0.02))
        T.append(dict(png=nar(f'n16_n{k}', [l1] + ([l2] if l2 else []), y=1250), a=a, b=b))
        EP2_NAR.append((a, b, l1 + (' ' + l2 if l2 else '')))
    R = lambda n, pos, a, b: dict(png=route_png(n, pos), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('n16_r0', 0.0, e[3], e[4]), R('n16_r05', 0.6, e[4], e[8]), R('n16_r1', 1.0, e[8], e[10]),
          R('n16_r2', 2.0, e[12], e[14]), R('n16_r25', 2.5, e[14], e[18]), R('n16_r3', 3.0, e[18], e[19]),
          dict(png=stamp_png('n16_t1', '새벽 1:11 · 브라이언트파크'), a=e[8], b=e[9]),
          dict(png=stamp_png('n16_t2', '새벽 1:14 · 타임스퀘어'), a=e[12], b=e[13]),
          dict(png=stamp_png('n16_t3', '새벽 1:27 · 7번가'), a=e[15], b=e[16]),
          dict(png=stamp_png('n16_t4', '새벽 1:58 · 집 가는 기차'), a=e[18], b=e[19]),
          dict(png=text_png('n16_p2', ['교대!'], 760, size=120, color=YEL), a=e[16] + 0.5, b=e[17]),
          dict(png=sub('n16_s8', '"뉴욕 야경도 보면서 걸어가고…"'), a=e[10] + 0.05, b=e[11]),
          dict(png=text_png('n16_s9', ['지혜: "감사하네요"'], 1250, size=92), a=e[11] + 0.05, b=e[11] + 2.5),
          dict(png=text_png('n16_s9b', ['(진심)'], 1370, size=60, font=FM, stroke=5), a=e[11] + 0.5, b=e[11] + 2.5),
          dict(png=text_png('n16_s10', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=e[11] + 2.5, b=e[12]),
          dict(png=text_png('n16_s10b', ['(안 믿음ㅋㅋ)'], 1400, size=64, font=FM, stroke=5), a=e[11] + 2.9, b=e[12]),
          dict(png=text_png('n16_nx', [('3편 · 공연 당일', YEL)], 290, size=60, box=True), a=e[19], b=tot, fi=0.08),
          dict(png=stamp_png('n16_t5', '그날 낮 12:39'), a=e[19], b=e[20]),
          dict(png=stamp_png('n16_t6', '그날 밤 · 공연장'), a=e[21], b=e[22]),
          dict(png=text_png('n16_end', [('팔로우하고 3편 보기', YEL)], 1080, size=84), a=e[19] + 0.15, b=tot, fi=0.1),
          dict(png=text_png('n16_brand', ['MENUHA ENSEMBLE'], 1450, size=40, font=FM, stroke=4), a=e[22] + 0.3, b=tot)]
    render('20261214_메누하_귀갓길 2편_v16_나레이션판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[10] - 0.2, e[12] - 0.1)))
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 대본_v16_복사용.txt', 'w') as f:
        f.write('\n'.join(t for _, _, t in EP2_NAR) + '\n')
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 타임코드_v16.txt', 'w') as f:
        for a, b, t in EP2_NAR: f.write(f'{a:5.1f}s ~ {b:5.1f}s  {t}\n')
        f.write(f'{e[10]:5.1f}s ~ {e[12]:5.1f}s  [현장 목소리]\n')
    with open(OUT + 'v14_narpos.json', 'w') as f: json.dump(NARPOS, f)
    mix_narration(OUT + '20261214_메누하_귀갓길 2편_v16_나레이션판.mp4', NARPOS, OUT + '20261214_메누하_귀갓길 2편_v16_완성.mp4')


def ep2_v17():
    """v9 = v8 + 마케팅 데스크 의견(12/13): 첫 3초에 '감사하다네요' 1초 미리보기 → 되감기, '40불' 노랑, 약 35~37초."""
    BL = (650, 60, 300, 640); M = 0.0
    clips = [dict(src='IMG_5408.MOV', t0=22.85, t1=24.1, z=(1.45, 1.6), c=(0.38, 0.38)),      # 0 미리보기(실제 목소리)
             dict(src='IMG_5408.MOV', t0=13.0, t1=23.2, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.2, 1.2), c=(0.38, 0.38)),  # 1 되감기
             dict(src='IMG_5401.MOV', t0=4.8, t1=7.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.3)),       # 2 그랜드센트럴+크라이슬러
             dict(src='IMG_5401.MOV', t0=10.3, t1=12.3, vol=M, z=(1.05, 1.15)),                 # 3 짐
             dict(src='IMG_5402.MOV', t0=1.0, t1=1.8, vol=M),                                   # 4 몽타주1
             dict(src='IMG_5403.MOV', t0=3.0, t1=3.8, vol=M),                                   # 5
             dict(src='IMG_5404.MOV', t0=0.5, t1=1.3, vol=M),                                   # 6
             dict(src='IMG_5407.MOV', t0=2.0, t1=2.8, vol=M),                                   # 7
             dict(src='IMG_5409.MOV', t0=4.9, t1=7.3, vol=M, z=(1.1, 1.25), c=(0.5, 0.35)),     # 8 브라이언트파크 셀카
             dict(src='IMG_5408.MOV', t0=14.0, t1=16.5, vol=M, z=(1.0, 1.05), c=(0.4, 0.4)),    # 9 리드
             dict(src='IMG_5408.MOV', t0=16.5, t1=20.3, z=(1.05, 1.12), c=(0.4, 0.4)),          # 10 실제 목소리
             dict(src='IMG_5408.MOV', t0=20.3, t1=24.3, z=(1.15, 1.6), c=(0.38, 0.38)),         # 11 실제 목소리
             dict(src='IMG_5409.MOV', t0=24.2, t1=25.2, vol=M),                                 # 12 몽타주2
             dict(src='IMG_5410.MOV', t0=2.0, t1=3.0, vol=M),                                   # 13
             dict(src='IMG_5411.MOV', t0=17.5, t1=18.5, vol=M),                                 # 14
             dict(src='IMG_3405.MOV', t0=9.0, t1=10.0, vol=M),                                  # 15
             dict(src='IMG_3404.MOV', t0=2.0, t1=4.2, vol=M),                                   # 16 교대
             dict(src='IMG_3405.MOV', t0=46.0, t1=46.6, vol=M, z=(1.0, 1.1)),                   # 17 트리
             dict(src='IMG_3407.MOV', t0=10.0, t1=13.6, vol=M, blur=BL),                        # 18 칙필레
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_3416.MOV', t0=1.0, t1=1.9, vol=M, z=(1.05, 1.15)),                # 19 3편 예고: 낮 연습
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_3427.MOV', t0=6.8, t1=7.7, vol=M, z=(1.15, 1.25), c=(0.6, 0.6)),   # 20 리허설
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_8599.MOV', t0=2.5, t1=3.9, vol=M, z=(1.0, 1.08)),                  # 21 만석 객석
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_8600.MOV', t0=7.7, t1=9.5, vol=M)]                                  # 22 배우 렌즈 미소
    # v13: 대표 나레이션 녹음(1.12배속)에 맞춰 각 장면 길이를 늘림
    import json
    NARW = SC + 'nar17/'
    LD = [float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', NARW + f'L{k}.wav'],
                               capture_output=True, text=True).stdout) for k in range(8)]
    SLOTS = [(2, 2), (3, 3), (4, 7), (8, 9), (12, 15), (16, 16), (18, 18), (19, 21)]
    def srclen(c):
        return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', os.path.join(RAW, c['src'])],
                                    capture_output=True, text=True).stdout)
    for k, (c0, c1) in enumerate(SLOTS):
        cur = sum(clips[j]['t1'] - clips[j]['t0'] for j in range(c0, c1 + 1))
        need = LD[k] + 0.25 - cur
        if need < 0:   # v15: 나레이션보다 긴 장면은 줄임(컷당 최소 0.7초)
            for j in range(c0, c1 + 1):
                c = clips[j]; L = c['t1'] - c['t0']; nl = max(0.7, L + need * L / cur)
                nxt = clips[j + 1] if j + 1 < len(clips) else None
                contiguous = nxt is not None and nxt['src'] == c['src'] and abs(nxt['t0'] - c['t1']) < 0.05
                if contiguous: c['t0'] = c['t1'] - nl
                else: c['t1'] = c['t0'] + nl
            continue
        for j in range(c0, c1 + 1):
            c = clips[j]; L = c['t1'] - c['t0']; nl = L + need * L / cur
            nxt = clips[j + 1] if j + 1 < len(clips) else None
            contiguous = nxt is not None and nxt['src'] == c['src'] and abs(nxt['t0'] - c['t1']) < 0.05
            if not contiguous and c['t0'] + nl <= srclen(c) - 0.05: c['t1'] = c['t0'] + nl
            else: c['t0'] = max(0.0, c['t1'] - nl)
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', 1))
    tot = e[-1]
    N = [((2, 2), '택시비 40불 앞에서,', '이들은 걷기를 택했다.'),
         ((3, 3), '카메라 두 대, 마이크 다섯 개, 악기, 캐리어.', '…이사 가는 걸까?'),
         ((4, 7), '새벽 1시의 뉴욕. 이 시간에 이 짐을 끄는 건,', '이들뿐이다.'),
         ((8, 9), '브라이언트 파크. 그런데 놀랍게도,', '이 상황에서 감사가 나온다.'),
         ((12, 15), '타임스퀘어를 지나 7번가.', None),
         ((16, 16), '팔이 한계에 다다르면… 교대.', None),
         ((18, 18), '1시 58분, 마침내 기차.', '고생 끝의 보상은… 칙필레.'),
         ((19, 21), '그런데 이 사람들,', '오늘 밤이 공연이다.')]
    T = [dict(png=text_png('n17_tease', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('n17_rw', ['◀◀  15분 전'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('n17_hook', [('택시비 40불', YEL), '아끼려고 짐 들고 맨해튼 횡단'], 380, size=72), a=e[2], b=e[3]),
         dict(png=label('n17', 2), a=e[3], b=e[19], fi=0.1, fo=0.01)]
    EP2_NAR.clear(); NARPOS = []
    for k, ((c0, c1), l1, l2) in enumerate(N):
        a, b = e[c0] + 0.1, e[c1 + 1] - 0.08
        NARPOS.append((NARW + f'L{k}.wav', a + 0.02))
        T.append(dict(png=nar(f'n17_n{k}', [l1] + ([l2] if l2 else []), y=1250), a=a, b=b))
        EP2_NAR.append((a, b, l1 + (' ' + l2 if l2 else '')))
    R = lambda n, pos, a, b: dict(png=route_png(n, pos), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('n17_r0', 0.0, e[3], e[4]), R('n17_r05', 0.6, e[4], e[8]), R('n17_r1', 1.0, e[8], e[10]),
          R('n17_r2', 2.0, e[12], e[14]), R('n17_r25', 2.5, e[14], e[18]), R('n17_r3', 3.0, e[18], e[19]),
          dict(png=stamp_png('n17_t1', '새벽 1:11 · 브라이언트파크'), a=e[8], b=e[9]),
          dict(png=stamp_png('n17_t2', '새벽 1:14 · 타임스퀘어'), a=e[12], b=e[13]),
          dict(png=stamp_png('n17_t3', '새벽 1:27 · 7번가'), a=e[15], b=e[16]),
          dict(png=stamp_png('n17_t4', '새벽 1:58 · 집 가는 기차'), a=e[18], b=e[19]),
          dict(png=text_png('n17_p2', ['교대!'], 760, size=120, color=YEL), a=e[16] + 0.5, b=e[17]),
          dict(png=sub('n17_s8', '"뉴욕 야경도 보면서 걸어가고…"'), a=e[10] + 0.05, b=e[11]),
          dict(png=text_png('n17_s9', ['지혜: "감사하네요"'], 1250, size=92), a=e[11] + 0.05, b=e[11] + 2.5),
          dict(png=text_png('n17_s9b', ['(진심)'], 1370, size=60, font=FM, stroke=5), a=e[11] + 0.5, b=e[11] + 2.5),
          dict(png=text_png('n17_s10', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=e[11] + 2.5, b=e[12]),
          dict(png=text_png('n17_s10b', ['(안 믿음ㅋㅋ)'], 1400, size=64, font=FM, stroke=5), a=e[11] + 2.9, b=e[12]),
                    dict(png=stamp_png('n17_t5', '그날 낮 12:39'), a=e[19], b=e[20]),
          dict(png=stamp_png('n17_t6', '그날 밤 · 공연장'), a=e[21], b=e[22]),
          dict(png=text_png('n17_end', ['3편: 공연 당일', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 1.4, b=tot),]
    render('20261214_메누하_귀갓길 2편_v17_나레이션판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[10] - 0.2, e[12] - 0.1)))
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 대본_v17_복사용.txt', 'w') as f:
        f.write('\n'.join(t for _, _, t in EP2_NAR) + '\n')
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 타임코드_v17.txt', 'w') as f:
        for a, b, t in EP2_NAR: f.write(f'{a:5.1f}s ~ {b:5.1f}s  {t}\n')
        f.write(f'{e[10]:5.1f}s ~ {e[12]:5.1f}s  [현장 목소리]\n')
    with open(OUT + 'v14_narpos.json', 'w') as f: json.dump(NARPOS, f)
    mix_narration(OUT + '20261214_메누하_귀갓길 2편_v17_나레이션판.mp4', NARPOS, OUT + '20261214_메누하_귀갓길 2편_v17_완성.mp4')


def ep2_v18():
    """v9 = v8 + 마케팅 데스크 의견(12/13): 첫 3초에 '감사하다네요' 1초 미리보기 → 되감기, '40불' 노랑, 약 35~37초."""
    BL = (650, 60, 300, 640); M = 0.0
    clips = [dict(src='IMG_5408.MOV', t0=22.85, t1=24.1, z=(1.45, 1.6), c=(0.38, 0.38)),      # 0 미리보기(실제 목소리)
             dict(src='IMG_5408.MOV', t0=13.0, t1=23.2, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.2, 1.2), c=(0.38, 0.38)),  # 1 되감기
             dict(src='IMG_5401.MOV', t0=4.8, t1=7.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.3)),       # 2 그랜드센트럴+크라이슬러
             dict(src='IMG_5401.MOV', t0=10.3, t1=12.3, vol=M, z=(1.05, 1.15)),                 # 3 짐
             dict(src='IMG_5402.MOV', t0=1.0, t1=1.8, vol=M),                                   # 4 몽타주1
             dict(src='IMG_5403.MOV', t0=3.0, t1=3.8, vol=M),                                   # 5
             dict(src='IMG_5404.MOV', t0=0.5, t1=1.3, vol=M),                                   # 6
             dict(src='IMG_5407.MOV', t0=2.0, t1=2.8, vol=M),                                   # 7
             dict(src='IMG_5409.MOV', t0=4.9, t1=7.3, vol=M, z=(1.1, 1.25), c=(0.5, 0.35)),     # 8 브라이언트파크 셀카
             dict(src='IMG_5408.MOV', t0=14.0, t1=16.5, vol=M, z=(1.0, 1.05), c=(0.4, 0.4)),    # 9 리드
             dict(src='IMG_5408.MOV', t0=16.5, t1=20.3, z=(1.05, 1.12), c=(0.4, 0.4)),          # 10 실제 목소리
             dict(src='IMG_5408.MOV', t0=20.3, t1=24.3, z=(1.15, 1.6), c=(0.38, 0.38)),         # 11 실제 목소리
             dict(src='IMG_5409.MOV', t0=24.2, t1=25.2, vol=M),                                 # 12 몽타주2
             dict(src='IMG_5410.MOV', t0=2.0, t1=3.0, vol=M),                                   # 13
             dict(src='IMG_5411.MOV', t0=17.5, t1=18.5, vol=M),                                 # 14
             dict(src='IMG_3405.MOV', t0=9.0, t1=10.0, vol=M),                                  # 15
             dict(src='IMG_3404.MOV', t0=2.0, t1=4.2, vol=M),                                   # 16 교대
             dict(src='IMG_3405.MOV', t0=46.0, t1=46.6, vol=M, z=(1.0, 1.1)),                   # 17 트리
             dict(src='IMG_3407.MOV', t0=10.0, t1=13.6, vol=M, blur=BL),                        # 18 칙필레
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_3416.MOV', t0=1.0, t1=1.9, vol=M, z=(1.05, 1.15)),                # 19 3편 예고: 낮 연습
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_3427.MOV', t0=6.8, t1=7.7, vol=M, z=(1.15, 1.25), c=(0.6, 0.6)),   # 20 리허설
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_8599.MOV', t0=2.5, t1=3.9, vol=M, z=(1.0, 1.08)),                  # 21 만석 객석
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_8600.MOV', t0=7.7, t1=9.5, vol=M)]                                  # 22 배우 렌즈 미소
    # v13: 대표 나레이션 녹음(1.12배속)에 맞춰 각 장면 길이를 늘림
    import json
    NARW = SC + 'nar18/'
    LD = [float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', NARW + f'L{k}.wav'],
                               capture_output=True, text=True).stdout) for k in range(8)]
    SLOTS = [(2, 2), (3, 3), (4, 7), (8, 9), (12, 15), (16, 16), (18, 18), (19, 21)]
    def srclen(c):
        return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', os.path.join(RAW, c['src'])],
                                    capture_output=True, text=True).stdout)
    for k, (c0, c1) in enumerate(SLOTS):
        cur = sum(clips[j]['t1'] - clips[j]['t0'] for j in range(c0, c1 + 1))
        need = LD[k] + 0.25 - cur
        if need < 0:   # v15: 나레이션보다 긴 장면은 줄임(컷당 최소 0.7초)
            for j in range(c0, c1 + 1):
                c = clips[j]; L = c['t1'] - c['t0']; nl = max(0.7, L + need * L / cur)
                nxt = clips[j + 1] if j + 1 < len(clips) else None
                contiguous = nxt is not None and nxt['src'] == c['src'] and abs(nxt['t0'] - c['t1']) < 0.05
                if contiguous: c['t0'] = c['t1'] - nl
                else: c['t1'] = c['t0'] + nl
            continue
        for j in range(c0, c1 + 1):
            c = clips[j]; L = c['t1'] - c['t0']; nl = L + need * L / cur
            nxt = clips[j + 1] if j + 1 < len(clips) else None
            contiguous = nxt is not None and nxt['src'] == c['src'] and abs(nxt['t0'] - c['t1']) < 0.05
            if not contiguous and c['t0'] + nl <= srclen(c) - 0.05: c['t1'] = c['t0'] + nl
            else: c['t0'] = max(0.0, c['t1'] - nl)
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', 1))
    tot = e[-1]
    N = [((2, 2), '택시비 40불 앞에서,', '이들은 걷기를 택했다.'),
         ((3, 3), '카메라 두 대, 마이크 다섯 개, 악기, 캐리어.', '…이사 가는 걸까?'),
         ((4, 7), '새벽 1시의 뉴욕. 이 시간에 이 짐을 끄는 건,', '이들뿐이다.'),
         ((8, 9), '브라이언트 파크. 그런데 놀랍게도,', '이 상황에서 감사가 나온다.'),
         ((12, 15), '타임스퀘어를 지나 7번가.', None),
         ((16, 16), '팔이 한계에 다다르면… 교대.', None),
         ((18, 18), '1시 58분, 마침내 기차.', '고생 끝의 보상은… 칙필레.'),
         ((19, 21), '그런데 이 사람들,', '오늘 밤이 공연이다.')]
    T = [dict(png=text_png('n18_tease', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('n18_rw', ['◀◀  15분 전'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('n18_hook', [('택시비 40불', YEL), '아끼려고 짐 들고 맨해튼 횡단'], 380, size=72), a=e[2], b=e[3]),
         dict(png=label('n18', 2), a=e[3], b=e[19], fi=0.1, fo=0.01)]
    EP2_NAR.clear(); NARPOS = []
    for k, ((c0, c1), l1, l2) in enumerate(N):
        a, b = e[c0] + 0.1, e[c1 + 1] - 0.08
        NARPOS.append((NARW + f'L{k}.wav', a + 0.02))
        T.append(dict(png=nar(f'n18_n{k}', [l1] + ([l2] if l2 else []), y=1250), a=a, b=b))
        EP2_NAR.append((a, b, l1 + (' ' + l2 if l2 else '')))
    R = lambda n, pos, a, b: dict(png=route_png(n, pos), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('n18_r0', 0.0, e[3], e[4]), R('n18_r05', 0.6, e[4], e[8]), R('n18_r1', 1.0, e[8], e[10]),
          R('n18_r2', 2.0, e[12], e[14]), R('n18_r25', 2.5, e[14], e[18]), R('n18_r3', 3.0, e[18], e[19]),
          dict(png=stamp_png('n18_t1', '새벽 1:11 · 브라이언트파크'), a=e[8], b=e[9]),
          dict(png=stamp_png('n18_t2', '새벽 1:14 · 타임스퀘어'), a=e[12], b=e[13]),
          dict(png=stamp_png('n18_t3', '새벽 1:27 · 7번가'), a=e[15], b=e[16]),
          dict(png=stamp_png('n18_t4', '새벽 1:58 · 집 가는 기차'), a=e[18], b=e[19]),
          dict(png=text_png('n18_p2', ['교대!'], 760, size=120, color=YEL), a=e[16] + 0.5, b=e[17]),
          dict(png=sub('n18_s8', '"뉴욕 야경도 보면서 걸어가고…"'), a=e[10] + 0.05, b=e[11]),
          dict(png=text_png('n18_s9', ['지혜: "감사하네요"'], 1250, size=92), a=e[11] + 0.05, b=e[11] + 2.5),
          dict(png=text_png('n18_s9b', ['(진심)'], 1370, size=60, font=FM, stroke=5), a=e[11] + 0.5, b=e[11] + 2.5),
          dict(png=text_png('n18_s10', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=e[11] + 2.5, b=e[12]),
          dict(png=text_png('n18_s10b', ['(안 믿음ㅋㅋ)'], 1400, size=64, font=FM, stroke=5), a=e[11] + 2.9, b=e[12]),
                    dict(png=stamp_png('n18_t5', '그날 낮 12:39'), a=e[19], b=e[20]),
          dict(png=stamp_png('n18_t6', '그날 밤 · 공연장'), a=e[21], b=e[22]),
          dict(png=text_png('n18_end', ['3편: 공연 당일', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 1.4, b=tot),]
    render('20261214_메누하_귀갓길 2편_v18_나레이션판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[10] - 0.2, e[12] - 0.1)))
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 대본_v18_복사용.txt', 'w') as f:
        f.write('\n'.join(t for _, _, t in EP2_NAR) + '\n')
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 타임코드_v18.txt', 'w') as f:
        for a, b, t in EP2_NAR: f.write(f'{a:5.1f}s ~ {b:5.1f}s  {t}\n')
        f.write(f'{e[10]:5.1f}s ~ {e[12]:5.1f}s  [현장 목소리]\n')
    with open(OUT + 'v14_narpos.json', 'w') as f: json.dump(NARPOS, f)
    mix_narration(OUT + '20261214_메누하_귀갓길 2편_v18_나레이션판.mp4', NARPOS, OUT + '20261214_메누하_귀갓길 2편_v18_완성.mp4')


def ep2_v19():
    """v9 = v8 + 마케팅 데스크 의견(12/13): 첫 3초에 '감사하다네요' 1초 미리보기 → 되감기, '40불' 노랑, 약 35~37초."""
    BL = (650, 60, 300, 640); M = 0.0
    clips = [dict(src='IMG_5408.MOV', t0=22.85, t1=24.1, z=(1.45, 1.6), c=(0.38, 0.38)),      # 0 미리보기(실제 목소리)
             dict(src='IMG_5408.MOV', t0=13.0, t1=23.2, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.2, 1.2), c=(0.38, 0.38)),  # 1 되감기
             dict(src='IMG_5401.MOV', t0=4.8, t1=7.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.3)),       # 2 그랜드센트럴+크라이슬러
             dict(src='IMG_5401.MOV', t0=10.3, t1=12.3, vol=M, z=(1.05, 1.15)),                 # 3 짐
             dict(src='IMG_5402.MOV', t0=1.0, t1=1.8, vol=M),                                   # 4 몽타주1
             dict(src='IMG_5403.MOV', t0=3.0, t1=3.8, vol=M),                                   # 5
             dict(src='IMG_5404.MOV', t0=0.5, t1=1.3, vol=M),                                   # 6
             dict(src='IMG_5407.MOV', t0=2.0, t1=2.8, vol=M),                                   # 7
             dict(src='IMG_5409.MOV', t0=4.9, t1=7.3, vol=M, z=(1.1, 1.25), c=(0.5, 0.35)),     # 8 브라이언트파크 셀카
             dict(src='IMG_5408.MOV', t0=14.0, t1=16.5, vol=M, z=(1.0, 1.05), c=(0.4, 0.4)),    # 9 리드
             dict(src='IMG_5408.MOV', t0=16.5, t1=20.3, z=(1.05, 1.12), c=(0.4, 0.4)),          # 10 실제 목소리
             dict(src='IMG_5408.MOV', t0=20.3, t1=24.3, z=(1.15, 1.6), c=(0.38, 0.38)),         # 11 실제 목소리
             dict(src='IMG_5409.MOV', t0=24.2, t1=25.2, vol=M),                                 # 12 몽타주2
             dict(src='IMG_5410.MOV', t0=2.0, t1=3.0, vol=M),                                   # 13
             dict(src='IMG_5411.MOV', t0=17.5, t1=18.5, vol=M),                                 # 14
             dict(src='IMG_3405.MOV', t0=9.0, t1=10.0, vol=M),                                  # 15
             dict(src='IMG_3404.MOV', t0=2.0, t1=4.2, vol=M),                                   # 16 교대
             dict(src='IMG_3405.MOV', t0=46.0, t1=46.6, vol=M, z=(1.0, 1.1)),                   # 17 트리
             dict(src='IMG_3407.MOV', t0=10.0, t1=13.6, vol=M, blur=BL),                        # 18 칙필레
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_3416.MOV', t0=1.0, t1=1.9, vol=M, z=(1.05, 1.15)),                # 19 3편 예고: 낮 연습
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_3427.MOV', t0=6.8, t1=7.7, vol=M, z=(1.15, 1.25), c=(0.6, 0.6)),   # 20 리허설
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_8599.MOV', t0=2.5, t1=3.9, vol=M, z=(1.0, 1.08)),                  # 21 만석 객석
             dict(src='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/IMG_8600.MOV', t0=7.7, t1=9.5, vol=M)]                                  # 22 배우 렌즈 미소
    # v13: 대표 나레이션 녹음(1.12배속)에 맞춰 각 장면 길이를 늘림
    import json
    NARW = SC + 'nar18/'
    LD = [float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', NARW + f'L{k}.wav'],
                               capture_output=True, text=True).stdout) for k in range(8)]
    SLOTS = [(2, 2), (3, 3), (4, 7), (8, 9), (12, 15), (16, 16), (18, 18), (19, 21)]
    def srclen(c):
        return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', os.path.join(RAW, c['src'])],
                                    capture_output=True, text=True).stdout)
    for k, (c0, c1) in enumerate(SLOTS):
        cur = sum(clips[j]['t1'] - clips[j]['t0'] for j in range(c0, c1 + 1))
        need = LD[k] + 0.25 - cur
        if need < 0:   # v15: 나레이션보다 긴 장면은 줄임(컷당 최소 0.7초)
            for j in range(c0, c1 + 1):
                c = clips[j]; L = c['t1'] - c['t0']; nl = max(0.7, L + need * L / cur)
                nxt = clips[j + 1] if j + 1 < len(clips) else None
                contiguous = nxt is not None and nxt['src'] == c['src'] and abs(nxt['t0'] - c['t1']) < 0.05
                if contiguous: c['t0'] = c['t1'] - nl
                else: c['t1'] = c['t0'] + nl
            continue
        for j in range(c0, c1 + 1):
            c = clips[j]; L = c['t1'] - c['t0']; nl = L + need * L / cur
            nxt = clips[j + 1] if j + 1 < len(clips) else None
            contiguous = nxt is not None and nxt['src'] == c['src'] and abs(nxt['t0'] - c['t1']) < 0.05
            if not contiguous and c['t0'] + nl <= srclen(c) - 0.05: c['t1'] = c['t0'] + nl
            else: c['t0'] = max(0.0, c['t1'] - nl)
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', 1))
    tot = e[-1]
    N = [((2, 2), '택시비 40불 앞에서,', '이들은 걷기를 택했다.'),
         ((3, 3), '카메라 두 대, 마이크 다섯 개, 악기, 캐리어.', '…이사 가는 걸까?'),
         ((4, 7), '새벽 1시의 뉴욕. 이 시간에 이 짐을 끄는 건,', '이들뿐이다.'),
         ((8, 9), '브라이언트 파크. 그런데 놀랍게도,', '이 상황에서 감사가 나온다.'),
         ((12, 15), '타임스퀘어를 지나 7번가.', None),
         ((16, 16), '팔이 한계에 다다르면… 교대.', None),
         ((18, 18), '1시 58분, 마침내 기차.', '고생 끝의 보상은… 칙필레.'),
         ((19, 21), '그런데 이 사람들,', '오늘 밤이 공연이다.')]
    T = [dict(png=text_png('n19_tease', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('n19_rw', ['◀◀  15분 전'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('n19_hook', [('택시비 40불', YEL), '아끼려고 짐 들고 맨해튼 횡단'], 380, size=72), a=0.0, b=e[3], fi=0.01),
         dict(png=label('n19', 2), a=e[3], b=e[19], fi=0.1, fo=0.01)]
    EP2_NAR.clear(); NARPOS = []
    for k, ((c0, c1), l1, l2) in enumerate(N):
        a, b = e[c0] + 0.1, e[c1 + 1] - 0.08
        NARPOS.append((NARW + f'L{k}.wav', a + 0.02))
        T.append(dict(png=nar(f'n19_n{k}', [l1] + ([l2] if l2 else []), y=1250), a=a, b=b))
        EP2_NAR.append((a, b, l1 + (' ' + l2 if l2 else '')))
    R = lambda n, pos, a, b: dict(png=route_png(n, pos), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('n19_r0', 0.0, e[3], e[4]), R('n19_r05', 0.6, e[4], e[8]), R('n19_r1', 1.0, e[8], e[10]),
          R('n19_r2', 2.0, e[12], e[14]), R('n19_r25', 2.5, e[14], e[18]), R('n19_r3', 3.0, e[18], e[19]),
          dict(png=stamp_png('n19_t1', '새벽 1:11 · 브라이언트파크'), a=e[8], b=e[9]),
          dict(png=stamp_png('n19_t2', '새벽 1:14 · 타임스퀘어'), a=e[12], b=e[13]),
          dict(png=stamp_png('n19_t3', '새벽 1:27 · 7번가'), a=e[15], b=e[16]),
          dict(png=stamp_png('n19_t4', '새벽 1:58 · 집 가는 기차'), a=e[18], b=e[19]),
          dict(png=text_png('n19_p2', ['교대!'], 760, size=120, color=YEL), a=e[16] + 0.5, b=e[17]),
          dict(png=sub('n19_s8', '"뉴욕 야경도 보면서 걸어가고…"'), a=e[10] + 0.05, b=e[11]),
          dict(png=text_png('n19_s9', ['지혜: "감사하네요"'], 1250, size=92), a=e[11] + 0.05, b=e[11] + 2.5),
          dict(png=text_png('n19_s9b', ['(진심)'], 1370, size=60, font=FM, stroke=5), a=e[11] + 0.5, b=e[11] + 2.5),
          dict(png=text_png('n19_s10', ['"감사하다네요~"'], 1250, size=116, color=YEL), a=e[11] + 2.5, b=e[12]),
          dict(png=text_png('n19_s10b', ['(안 믿음ㅋㅋ)'], 1400, size=64, font=FM, stroke=5), a=e[11] + 2.9, b=e[12]),
                    dict(png=stamp_png('n19_t5', '그날 낮 12:39'), a=e[19], b=e[20]),
          dict(png=stamp_png('n19_t6', '그날 밤 · 공연장'), a=e[21], b=e[22]),
          dict(png=text_png('n19_end', ['3편: 공연 당일', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 1.4, b=tot),]
    render('20261214_메누하_귀갓길 2편_v19_나레이션판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[10] - 0.2, e[12] - 0.1)))
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 대본_v19_복사용.txt', 'w') as f:
        f.write('\n'.join(t for _, _, t in EP2_NAR) + '\n')
    with open(OUT + '20261214_메누하_귀갓길 2편_나레이션 타임코드_v19.txt', 'w') as f:
        for a, b, t in EP2_NAR: f.write(f'{a:5.1f}s ~ {b:5.1f}s  {t}\n')
        f.write(f'{e[10]:5.1f}s ~ {e[12]:5.1f}s  [현장 목소리]\n')
    with open(OUT + 'v14_narpos.json', 'w') as f: json.dump(NARPOS, f)
    mix_narration(OUT + '20261214_메누하_귀갓길 2편_v19_나레이션판.mp4', NARPOS, OUT + '20261214_메누하_귀갓길 2편_v19_완성.mp4')


G3 = '/tmp/claude-0/s/967157151719/scratchpad/gw3/src/'
G3N = '/tmp/claude-0/s/967157151719/scratchpad/gw3/new/'

def ep3_v1():
    """3편 v1(12/14): 공연 당일 낮~대기실. 첫 1초 현장 대사 '지금 시간이 몇 시지?' → 되감기, 리허설 10:30 예정→12:00 시작,
    첼리스트 진은애 맨해튼에서 오는 길, 캐리어 재등장, '지혜에게 성탄이란… 기쁨'(현장 목소리), 정장 대기실, 4편(공연) 예고. 약 27초.
    마케팅(대기실에서 끊기, 시각 스탬프, 끝 문구 2초+ 아래 20% 밖) + 리서치(25~30초, 미리보기 1초 이하) 반영."""
    M = 0.0
    clips = [dict(src=G3 + 'IMG_3428.MOV', t0=22.2, t1=23.45, z=(1.3, 1.4), c=(0.15, 0.85)),                      # 0 미리보기(현장 목소리)
             dict(src=G3 + 'IMG_3428.MOV', t0=8.0, t1=20.0, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.3, 1.3), c=(0.15, 0.85)),  # 1 되감기
             dict(src=G3 + 'IMG_3416.MOV', t0=0.4, t1=4.4, vol=M, z=(1.0, 1.12), c=(0.45, 0.35)),                   # 2 12:39 연습
             dict(src=G3 + 'IMG_3417.MOV', t0=4.3, t1=6.4, vol=M, z=(1.05, 1.15)),                                  # 3 악보
             dict(src=G3N + 'IMG_3415.MOV', t0=1.0, t1=2.7, vol=M, z=(1.0, 1.08)),                                  # 4 록펠러 트리
             dict(src=G3N + 'IMG_3416b.MOV', t0=10.6, t1=12.6, vol=M, z=(1.05, 1.1)),                               # 5 버스 창밖
             dict(src=G3 + 'IMG_3425.MOV', t0=1.0, t1=2.5, vol=M, z=(1.0, 1.1)),                                    # 6 캐리어
             dict(src=G3 + 'IMG_3427.MOV', t0=6.2, t1=8.2, vol=M, z=(1.15, 1.25), c=(0.6, 0.6)),                    # 7 배우 합류
             dict(src=G3 + 'IMG_3428.MOV', t0=262.0, t1=266.4, z=(1.1, 1.35), c=(0.3, 0.35)),                       # 8 현장 목소리: 성탄이란… 기쁨
             dict(src=G3 + 'IMG_3438.MOV', t0=3.0, t1=4.8, vol=M, z=(1.0, 1.08)),                                   # 9 무대
             dict(src=G3 + 'IMG_5420.MOV', t0=8.0, t1=10.6, vol=M, z=(1.0, 1.1)),                                   # 10 정장 대기실
             dict(src=G3 + 'IMG_8590.MOV', t0=5.0, t1=6.0, vol=M, z=(1.1, 1.15)),                                   # 11 4편 예고: 공연
             dict(src=G3 + 'IMG_8599.MOV', t0=2.3, t1=4.8, vol=M, z=(1.0, 1.08))]                                   # 12 만석 객석 + 끝 문구
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', 1))
    tot = e[-1]
    N = [((2, 2), '새벽 2시에 귀가한 이들.', '다음 날 리허설은 오전 10시 반.'),
         ((3, 3), '실제 시작은…', '12시.'),
         ((4, 5), '오후, 첼리스트 진은애는', '맨해튼에서 공연장으로.'),
         ((6, 7), '오후 4시,', '그 캐리어와 배우들이 도착.'),
         ((9, 9), '저녁, 무대가 채워진다.', None),
         ((10, 10), '그리고,', '정장을 입는다.')]
    T = [dict(png=text_png('e3_tease', ['"지금 시간이 몇 시지?"'], 1250, size=96, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('e3_rw', ['◀◀  그날 낮'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('e3_hook', ['공연 당일,', ('리허설은 10시 반이었다', YEL)], 380, size=72), a=0.0, b=e[3], fi=0.01),
         dict(png=label('e3', 3), a=e[3], b=e[11], fi=0.1, fo=0.01)]
    NAR = []
    for k, ((c0, c1), l1, l2) in enumerate(N):
        a, b = e[c0] + 0.1, e[c1 + 1] - 0.08
        T.append(dict(png=nar(f'e3_n{k}', [l1] + ([l2] if l2 else []), y=1250), a=a, b=b))
        NAR.append((a, b, l1 + (' ' + l2 if l2 else '')))
    T += [dict(png=stamp_png('e3_t1', '낮 12:39'), a=e[2], b=e[4]),
          dict(png=stamp_png('e3_t2', '오후 2:55 · 맨해튼'), a=e[4], b=e[6]),
          dict(png=stamp_png('e3_t3', '오후 4:08'), a=e[6], b=e[8]),
          dict(png=stamp_png('e3_t4', '오후 4:36 · 리허설'), a=e[8], b=e[9]),
          dict(png=stamp_png('e3_t5', '저녁 7:13'), a=e[9], b=e[10]),
          dict(png=stamp_png('e3_t6', '저녁 7:43 · 대기실'), a=e[10], b=e[11]),
          dict(png=stamp_png('e3_t7', '그날 밤'), a=e[11], b=tot),
          dict(png=text_png('e3_s1', ['"지혜에게 성탄이란?"'], 1250, size=88), a=e[8] + 0.3, b=e[8] + 3.0),
          dict(png=text_png('e3_s2', ['"기쁨"'], 1230, size=140, color=YEL), a=e[8] + 3.0, b=e[9]),
          dict(png=text_png('e3_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 2.5, b=tot)]
    render('20261215_메누하_귀갓길 3편_v1_자막판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[8] - 0.2, e[9] - 0.1)))
    with open(OUT + '20261215_메누하_귀갓길 3편_나레이션 대본_v1_복사용.txt', 'w') as f:
        f.write('\n'.join(t for _, _, t in NAR) + '\n')
    with open(OUT + '20261215_메누하_귀갓길 3편_나레이션 타임코드_v1.txt', 'w') as f:
        for a, b, t in NAR: f.write(f'{a:5.1f}s ~ {b:5.1f}s  {t}\n')
        f.write(f'{e[8]:5.1f}s ~ {e[9]:5.1f}s  [현장 목소리]\n')


def ep3_v2():
    """3편 v2(12/14): 대표가 알려준 실제 타임라인 반영(트리오 집 10:30 리허설, 새벽 4시 취침→12시 시작, 은애·찬희 맨해튼에서 공연장으로, 4:30부터 공연장 세팅·리허설). 이하 v1:: 공연 당일 낮~대기실. 첫 1초 현장 대사 '지금 시간이 몇 시지?' → 되감기, 리허설 10:30 예정→12:00 시작,
    첼리스트 진은애 맨해튼에서 오는 길, 캐리어 재등장, '지혜에게 성탄이란… 기쁨'(현장 목소리), 정장 대기실, 4편(공연) 예고. 약 27초.
    마케팅(대기실에서 끊기, 시각 스탬프, 끝 문구 2초+ 아래 20% 밖) + 리서치(25~30초, 미리보기 1초 이하) 반영."""
    M = 0.0
    clips = [dict(src=G3 + 'IMG_3428.MOV', t0=22.2, t1=23.45, z=(1.3, 1.4), c=(0.15, 0.85)),                      # 0 미리보기(현장 목소리)
             dict(src=G3 + 'IMG_3428.MOV', t0=8.0, t1=20.0, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.3, 1.3), c=(0.15, 0.85)),  # 1 되감기
             dict(src=G3 + 'IMG_3416.MOV', t0=0.4, t1=4.4, vol=M, z=(1.0, 1.12), c=(0.45, 0.35)),                   # 2 12:39 연습
             dict(src=G3 + 'IMG_3417.MOV', t0=4.3, t1=6.4, vol=M, z=(1.05, 1.15)),                                  # 3 악보
             dict(src=G3N + 'IMG_3415.MOV', t0=1.0, t1=2.7, vol=M, z=(1.0, 1.08)),                                  # 4 록펠러 트리
             dict(src=G3N + 'IMG_3416b.MOV', t0=10.6, t1=12.6, vol=M, z=(1.05, 1.1)),                               # 5 버스 창밖
             dict(src=G3 + 'IMG_3427.MOV', t0=1.0, t1=2.6, vol=M, z=(1.0, 1.1)),                                    # 6 공연장 세팅
             dict(src=G3 + 'IMG_3427.MOV', t0=6.2, t1=8.2, vol=M, z=(1.15, 1.25), c=(0.6, 0.6)),                    # 7 배우 합류
             dict(src=G3 + 'IMG_3428.MOV', t0=262.0, t1=266.4, z=(1.1, 1.35), c=(0.3, 0.35)),                       # 8 현장 목소리: 성탄이란… 기쁨
             dict(src=G3 + 'IMG_3438.MOV', t0=3.0, t1=4.8, vol=M, z=(1.0, 1.08)),                                   # 9 무대
             dict(src=G3 + 'IMG_5420.MOV', t0=8.0, t1=10.6, vol=M, z=(1.0, 1.1)),                                   # 10 정장 대기실
             dict(src=G3 + 'IMG_8590.MOV', t0=5.0, t1=6.0, vol=M, z=(1.1, 1.15)),                                   # 11 4편 예고: 공연
             dict(src=G3 + 'IMG_8599.MOV', t0=2.3, t1=4.8, vol=M, z=(1.0, 1.08))]                                   # 12 만석 객석 + 끝 문구
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', 1))
    tot = e[-1]
    N = [((2, 2), '새벽 4시에 잠든 트리오.', '집에서 10시 반 리허설 예정.'),
         ((3, 3), '결국… 12시에', '허겁지겁 시작.'),
         ((4, 5), '오후, 첼리스트 은애는', '맨해튼 일정을 마치고 찬희와 공연장으로.'),
         ((6, 7), '4시 반, 공연장에선', '세팅과 리허설이 한창.'),
         ((9, 9), '저녁, 무대가 채워진다.', None),
         ((10, 10), '그리고,', '정장을 입는다.')]
    T = [dict(png=text_png('e3b_tease', ['"지금 시간이 몇 시지?"'], 1250, size=96, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('e3b_rw', ['◀◀  그날 낮'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('e3b_hook', ['새벽 4시에 잠든 트리오의', ('10시 반 리허설', YEL)], 380, size=72), a=0.0, b=e[3], fi=0.01),
         dict(png=label('e3', 3), a=e[3], b=e[11], fi=0.1, fo=0.01)]
    NAR = []
    for k, ((c0, c1), l1, l2) in enumerate(N):
        a, b = e[c0] + 0.1, e[c1 + 1] - 0.08
        T.append(dict(png=nar(f'e3b_n{k}', [l1] + ([l2] if l2 else []), y=1250), a=a, b=b))
        NAR.append((a, b, l1 + (' ' + l2 if l2 else '')))
    T += [dict(png=stamp_png('e3b_t1', '낮 12:39 · 집'), a=e[2], b=e[4]),
          dict(png=stamp_png('e3b_t2', '오후 2:55 · 맨해튼'), a=e[4], b=e[6]),
          dict(png=stamp_png('e3b_t3', '오후 4:25 · 공연장'), a=e[6], b=e[8]),
          dict(png=stamp_png('e3b_t4', '오후 4:36 · 리허설'), a=e[8], b=e[9]),
          dict(png=stamp_png('e3b_t5', '저녁 7:13'), a=e[9], b=e[10]),
          dict(png=stamp_png('e3b_t6', '저녁 7:43 · 대기실'), a=e[10], b=e[11]),
          dict(png=stamp_png('e3b_t7', '그날 밤'), a=e[11], b=tot),
          dict(png=text_png('e3b_s1', ['"지혜에게 성탄이란?"'], 1250, size=88), a=e[8] + 0.3, b=e[8] + 3.0),
          dict(png=text_png('e3b_s2', ['"기쁨"'], 1230, size=140, color=YEL), a=e[8] + 3.0, b=e[9]),
          dict(png=text_png('e3b_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 2.5, b=tot)]
    render('20261215_메누하_귀갓길 3편_v2_자막판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[8] - 0.2, e[9] - 0.1)))
    with open(OUT + '20261215_메누하_귀갓길 3편_나레이션 대본_v2_복사용.txt', 'w') as f:
        f.write('\n'.join(t for _, _, t in NAR) + '\n')
    with open(OUT + '20261215_메누하_귀갓길 3편_나레이션 타임코드_v2.txt', 'w') as f:
        for a, b, t in NAR: f.write(f'{a:5.1f}s ~ {b:5.1f}s  {t}\n')
        f.write(f'{e[8]:5.1f}s ~ {e[9]:5.1f}s  [현장 목소리]\n')


def ep3_v3():
    """3편 v3(12/14): 대표 피드백 '컷이 차분하다, 브이로그형 릴스니까 더 재밌게, 화면 무빙 더 액티브하게'.
    컷 1~2초로 쪼갬, 펀치인 줌·패닝, 맨해튼 몽타주 5컷, 피아노 빨리 감기, '12:00' 팝. 타임라인은 v2와 같음."""
    M = 0.0
    clips = [dict(src=G3 + 'IMG_3428.MOV', t0=22.2, t1=23.45, z=(1.3, 1.55), c=(0.15, 0.85)),                       # 0 미리보기(현장 목소리)
             dict(src=G3 + 'IMG_3428.MOV', t0=8.0, t1=20.0, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.3, 1.3), c=(0.15, 0.85)),  # 1 되감기
             dict(src=G3 + 'IMG_3416.MOV', t0=0.3, t1=2.0, vol=M, z=(1.0, 1.28), c=(0.45, 0.3)),                     # 2 연습 펀치인
             dict(src=G3 + 'IMG_3416.MOV', t0=2.8, t1=4.6, vol=M, z=(1.3, 1.1), c=(0.2, 0.3), c2=(0.7, 0.4)),       # 3 패닝
             dict(src=G3 + 'IMG_3417.MOV', t0=4.3, t1=5.3, vol=M, z=(1.0, 1.4), c=(0.5, 0.4)),                      # 4 악보 줌
             dict(src=G3 + 'IMG_3417.MOV', t0=9.5, t1=11.0, vol=M, z=(1.25, 1.05), c=(0.3, 0.5), c2=(0.6, 0.6)),    # 5 키보드·첼로
             dict(src=G3N + 'IMG_3410.MOV', t0=3.0, t1=3.8, vol=M, z=(1.1, 1.25)),                                  # 6 맨해튼 인파
             dict(src=G3N + 'IMG_3411.MOV', t0=1.0, t1=1.8, vol=M, z=(1.25, 1.05), c=(0.5, 0.2), c2=(0.5, 0.6)),    # 7 깃발 거리
             dict(src=G3N + 'IMG_3415.MOV', t0=1.0, t1=1.9, vol=M, z=(1.0, 1.2), c=(0.5, 0.6)),                     # 8 록펠러 트리
             dict(src=G3N + 'IMG_3418.MOV', t0=2.0, t1=3.8, vol=M, spd=2.0, z=(1.05, 1.05)),                        # 9 버스 창밖 빨리
             dict(src=G3N + 'IMG_3416b.MOV', t0=10.8, t1=12.2, vol=M, z=(1.0, 1.2)),                                # 10 투나잇쇼 앞
             dict(src=G3 + 'IMG_3427.MOV', t0=1.0, t1=2.2, vol=M, z=(1.0, 1.15), c=(0.3, 0.6), c2=(0.6, 0.6)),      # 11 공연장 세팅
             dict(src=G3 + 'IMG_3427.MOV', t0=6.2, t1=7.9, vol=M, z=(1.15, 1.4), c=(0.6, 0.6)),                     # 12 배우 장난
             dict(src=G3 + 'IMG_3428.MOV', t0=262.0, t1=266.4, z=(1.05, 1.5), c=(0.3, 0.35)),                       # 13 현장 목소리: 성탄이란… 기쁨
             dict(src=G3 + 'IMG_3440.MOV', t0=100.0, t1=130.0, vol=M, spd=15.0, z=(1.0, 1.15)),                     # 14 피아노 빨리 감기
             dict(src=G3 + 'IMG_3438.MOV', t0=3.0, t1=4.2, vol=M, z=(1.2, 1.0)),                                    # 15 무대 줌아웃
             dict(src=G3 + 'IMG_5420.MOV', t0=8.0, t1=10.4, vol=M, z=(1.0, 1.3), c=(0.5, 0.4)),                     # 16 정장 대기실 펀치인
             dict(src=G3 + 'IMG_8590.MOV', t0=5.0, t1=6.0, vol=M, z=(1.15, 1.25)),                                  # 17 4편 예고: 공연
             dict(src=G3 + 'IMG_8599.MOV', t0=2.3, t1=4.8, vol=M, z=(1.0, 1.1))]                                    # 18 만석 객석 + 끝 문구
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    N = [((2, 3), '새벽 4시에 잠든 트리오.', '집에서 10시 반 리허설 예정.'),
         ((4, 5), '결국… 12시에', '허겁지겁 시작.'),
         ((6, 10), '오후, 첼리스트 은애는', '맨해튼 일정을 마치고 찬희와 공연장으로.'),
         ((11, 12), '4시 반, 공연장에선', '세팅과 리허설이 한창.'),
         ((14, 15), '저녁, 무대가 채워진다.', None),
         ((16, 16), '그리고,', '정장을 입는다.')]
    T = [dict(png=text_png('e3c_tease', ['"지금 시간이 몇 시지?"'], 1250, size=96, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('e3c_rw', ['◀◀  그날 낮'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('e3c_hook', ['새벽 4시에 잠든 트리오의', ('10시 반 리허설', YEL)], 380, size=72), a=0.0, b=e[4], fi=0.01),
         dict(png=label('e3c', 3), a=e[4], b=e[17], fi=0.1, fo=0.01)]
    NAR = []
    for k, ((c0, c1), l1, l2) in enumerate(N):
        a, b = e[c0] + 0.1, e[c1 + 1] - 0.08
        T.append(dict(png=nar(f'e3c_n{k}', [l1] + ([l2] if l2 else []), y=1250), a=a, b=b))
        NAR.append((a, b, l1 + (' ' + l2 if l2 else '')))
    T += [dict(png=stamp_png('e3c_t1', '낮 12:39 · 집'), a=e[2], b=e[4]),
          dict(png=text_png('e3c_pop', ['12:00'], 700, size=150, color=YEL), a=e[4] + 0.15, b=e[5], fi=0.04),
          dict(png=stamp_png('e3c_t2', '오후 2:55 · 맨해튼'), a=e[6], b=e[11]),
          dict(png=stamp_png('e3c_t3', '오후 4:25 · 공연장'), a=e[11], b=e[13]),
          dict(png=stamp_png('e3c_t4', '오후 4:36 · 리허설'), a=e[13], b=e[14]),
          dict(png=stamp_png('e3c_t5', '저녁 7:13'), a=e[14], b=e[16]),
          dict(png=stamp_png('e3c_t6', '저녁 7:43 · 대기실'), a=e[16], b=e[17]),
          dict(png=stamp_png('e3c_t7', '그날 밤'), a=e[17], b=tot),
          dict(png=text_png('e3c_ff', ['▶▶ x15'], 760, size=70, font=FM, stroke=6), a=e[14], b=e[15], fi=0.03),
          dict(png=text_png('e3c_s1', ['"지혜에게 성탄이란?"'], 1250, size=88), a=e[13] + 0.3, b=e[13] + 3.0),
          dict(png=text_png('e3c_s2', ['"기쁨"'], 1230, size=140, color=YEL), a=e[13] + 3.0, b=e[14], fi=0.04),
          dict(png=text_png('e3c_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 2.5, b=tot)]
    render('20261215_메누하_귀갓길 3편_v3_자막판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[13] - 0.2, e[14] - 0.1)))
    with open(OUT + '20261215_메누하_귀갓길 3편_나레이션 대본_v3_복사용.txt', 'w') as f:
        f.write('\n'.join(t for _, _, t in NAR) + '\n')


def ep3_v4():
    """3편 v4(12/14): 앞부분 글자 줄임(나레이션 한 줄씩, 위쪽 훅 한 줄·되감기까지만), 1·2편과 같은 요소로 통일(2편 경로 바 → 3편 장소 바 집→맨해튼→공연장→대기실). 이하 v3:: 대표 피드백 '컷이 차분하다, 브이로그형 릴스니까 더 재밌게, 화면 무빙 더 액티브하게'.
    컷 1~2초로 쪼갬, 펀치인 줌·패닝, 맨해튼 몽타주 5컷, 피아노 빨리 감기, '12:00' 팝. 타임라인은 v2와 같음."""
    M = 0.0
    clips = [dict(src=G3 + 'IMG_3428.MOV', t0=22.2, t1=23.45, z=(1.3, 1.55), c=(0.15, 0.85)),                       # 0 미리보기(현장 목소리)
             dict(src=G3 + 'IMG_3428.MOV', t0=8.0, t1=20.0, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.3, 1.3), c=(0.15, 0.85)),  # 1 되감기
             dict(src=G3 + 'IMG_3416.MOV', t0=0.3, t1=2.0, vol=M, z=(1.0, 1.28), c=(0.45, 0.3)),                     # 2 연습 펀치인
             dict(src=G3 + 'IMG_3416.MOV', t0=2.8, t1=4.6, vol=M, z=(1.3, 1.1), c=(0.2, 0.3), c2=(0.7, 0.4)),       # 3 패닝
             dict(src=G3 + 'IMG_3417.MOV', t0=4.3, t1=5.3, vol=M, z=(1.0, 1.4), c=(0.5, 0.4)),                      # 4 악보 줌
             dict(src=G3 + 'IMG_3417.MOV', t0=9.5, t1=11.0, vol=M, z=(1.25, 1.05), c=(0.3, 0.5), c2=(0.6, 0.6)),    # 5 키보드·첼로
             dict(src=G3N + 'IMG_3410.MOV', t0=3.0, t1=3.8, vol=M, z=(1.1, 1.25)),                                  # 6 맨해튼 인파
             dict(src=G3N + 'IMG_3411.MOV', t0=1.0, t1=1.8, vol=M, z=(1.25, 1.05), c=(0.5, 0.2), c2=(0.5, 0.6)),    # 7 깃발 거리
             dict(src=G3N + 'IMG_3415.MOV', t0=1.0, t1=1.9, vol=M, z=(1.0, 1.2), c=(0.5, 0.6)),                     # 8 록펠러 트리
             dict(src=G3N + 'IMG_3418.MOV', t0=2.0, t1=3.8, vol=M, spd=2.0, z=(1.05, 1.05)),                        # 9 버스 창밖 빨리
             dict(src=G3N + 'IMG_3416b.MOV', t0=10.8, t1=12.2, vol=M, z=(1.0, 1.2)),                                # 10 투나잇쇼 앞
             dict(src=G3 + 'IMG_3427.MOV', t0=1.0, t1=2.2, vol=M, z=(1.0, 1.15), c=(0.3, 0.6), c2=(0.6, 0.6)),      # 11 공연장 세팅
             dict(src=G3 + 'IMG_3427.MOV', t0=6.2, t1=7.9, vol=M, z=(1.15, 1.4), c=(0.6, 0.6)),                     # 12 배우 장난
             dict(src=G3 + 'IMG_3428.MOV', t0=262.0, t1=266.4, z=(1.05, 1.5), c=(0.3, 0.35)),                       # 13 현장 목소리: 성탄이란… 기쁨
             dict(src=G3 + 'IMG_3440.MOV', t0=100.0, t1=130.0, vol=M, spd=15.0, z=(1.0, 1.15)),                     # 14 피아노 빨리 감기
             dict(src=G3 + 'IMG_3438.MOV', t0=3.0, t1=4.2, vol=M, z=(1.2, 1.0)),                                    # 15 무대 줌아웃
             dict(src=G3 + 'IMG_5420.MOV', t0=8.0, t1=10.4, vol=M, z=(1.0, 1.3), c=(0.5, 0.4)),                     # 16 정장 대기실 펀치인
             dict(src=G3 + 'IMG_8590.MOV', t0=5.0, t1=6.0, vol=M, z=(1.15, 1.25)),                                  # 17 4편 예고: 공연
             dict(src=G3 + 'IMG_8599.MOV', t0=2.3, t1=4.8, vol=M, z=(1.0, 1.1))]                                    # 18 만석 객석 + 끝 문구
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    N = [((2, 2), '새벽 4시에 잠든 트리오.', None),
         ((3, 3), '10시 반 리허설 예정이었는데…', None),
         ((4, 5), '결국 12시에 허겁지겁 시작.', None),
         ((6, 7), '오후, 첼리스트 은애는', None),
         ((8, 10), '맨해튼에서 찬희와 공연장으로.', None),
         ((11, 12), '4시 반, 공연장은 세팅과 리허설 중.', None),
         ((14, 15), '저녁, 무대가 채워진다.', None),
         ((16, 16), '그리고, 정장을 입는다.', None)]
    T = [dict(png=text_png('e3d_tease', ['"지금 시간이 몇 시지?"'], 1250, size=96, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('e3d_rw', ['◀◀  그날 낮'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('e3d_hook', [('공연 당일, 리허설은 10시 반', YEL)], 380, size=68), a=0.0, b=e[2], fi=0.01),
         dict(png=label('e3c', 3), a=e[2], b=e[17], fi=0.1, fo=0.01)]
    NAR = []
    for k, ((c0, c1), l1, l2) in enumerate(N):
        a, b = e[c0] + 0.1, e[c1 + 1] - 0.08
        T.append(dict(png=nar(f'e3d_n{k}', [l1] + ([l2] if l2 else []), y=1250), a=a, b=b))
        NAR.append((a, b, l1 + (' ' + l2 if l2 else '')))
    ST3 = ['집', '맨해튼', '공연장', '대기실']
    R = lambda n, pos, a, b: dict(png=route_png(n, pos, stops=ST3), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('e3d_r0', 0.0, e[4], e[6]), R('e3d_r1', 1.0, e[6], e[11]), R('e3d_r2', 2.0, e[11], e[16]), R('e3d_r3', 3.0, e[16], e[17])]
    T += [dict(png=stamp_png('e3d_t1', '낮 12:39 · 집'), a=e[3], b=e[4]),
          dict(png=text_png('e3d_pop', ['12:00'], 700, size=150, color=YEL), a=e[4] + 0.15, b=e[5], fi=0.04),
          dict(png=stamp_png('e3d_t2', '오후 2:55 · 맨해튼'), a=e[6], b=e[11]),
          dict(png=stamp_png('e3d_t3', '오후 4:25 · 공연장'), a=e[11], b=e[13]),
          dict(png=stamp_png('e3d_t4', '오후 4:36 · 리허설'), a=e[13], b=e[14]),
          dict(png=stamp_png('e3d_t5', '저녁 7:13'), a=e[14], b=e[16]),
          dict(png=stamp_png('e3d_t6', '저녁 7:43 · 대기실'), a=e[16], b=e[17]),
          dict(png=stamp_png('e3d_t7', '그날 밤'), a=e[17], b=tot),
          dict(png=text_png('e3d_ff', ['▶▶ x15'], 760, size=70, font=FM, stroke=6), a=e[14], b=e[15], fi=0.03),
          dict(png=text_png('e3d_s1', ['"지혜에게 성탄이란?"'], 1250, size=88), a=e[13] + 0.3, b=e[13] + 3.0),
          dict(png=text_png('e3d_s2', ['"기쁨"'], 1230, size=140, color=YEL), a=e[13] + 3.0, b=e[14], fi=0.04),
          dict(png=text_png('e3d_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 2.5, b=tot)]
    render('20261215_메누하_귀갓길 3편_v4_자막판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[13] - 0.2, e[14] - 0.1)))
    with open(OUT + '20261215_메누하_귀갓길 3편_나레이션 대본_v4_복사용.txt', 'w') as f:
        f.write('\n'.join(t for _, _, t in NAR) + '\n')


def ep3_v6():
    """3편 v6(12/14): 대표 "아까 앞 장면(지금 시간이 몇 시지? → 되감기) 좋았다" → v4 앞부분 복원하되 글은 한 번에 하나씩: 미리보기엔 대사만, 되감기 "◀◀ 그날 아침", 이어서 v5식 위쪽 상황 문구 + 한 줄 나레이션. 이하 v4:: 앞부분 글자 줄임(나레이션 한 줄씩, 위쪽 훅 한 줄·되감기까지만), 1·2편과 같은 요소로 통일(2편 경로 바 → 3편 장소 바 집→맨해튼→공연장→대기실). 이하 v3:: 대표 피드백 '컷이 차분하다, 브이로그형 릴스니까 더 재밌게, 화면 무빙 더 액티브하게'.
    컷 1~2초로 쪼갬, 펀치인 줌·패닝, 맨해튼 몽타주 5컷, 피아노 빨리 감기, '12:00' 팝. 타임라인은 v2와 같음."""
    M = 0.0
    clips = [dict(src=G3 + 'IMG_3428.MOV', t0=22.2, t1=23.45, z=(1.3, 1.55), c=(0.15, 0.85)),                       # 0 미리보기(현장 목소리)
             dict(src=G3 + 'IMG_3428.MOV', t0=8.0, t1=20.0, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.3, 1.3), c=(0.15, 0.85)),  # 1 되감기
             dict(src=G3 + 'IMG_3416.MOV', t0=0.3, t1=2.0, vol=M, z=(1.0, 1.28), c=(0.45, 0.3)),                     # 2 연습 펀치인
             dict(src=G3 + 'IMG_3416.MOV', t0=2.8, t1=4.6, vol=M, z=(1.3, 1.1), c=(0.2, 0.3), c2=(0.7, 0.4)),       # 3 패닝
             dict(src=G3 + 'IMG_3417.MOV', t0=4.3, t1=5.3, vol=M, z=(1.0, 1.4), c=(0.5, 0.4)),                      # 4 악보 줌
             dict(src=G3 + 'IMG_3417.MOV', t0=9.5, t1=11.0, vol=M, z=(1.25, 1.05), c=(0.3, 0.5), c2=(0.6, 0.6)),    # 5 키보드·첼로
             dict(src=G3N + 'IMG_3410.MOV', t0=3.0, t1=3.8, vol=M, z=(1.1, 1.25)),                                  # 6 맨해튼 인파
             dict(src=G3N + 'IMG_3411.MOV', t0=1.0, t1=1.8, vol=M, z=(1.25, 1.05), c=(0.5, 0.2), c2=(0.5, 0.6)),    # 7 깃발 거리
             dict(src=G3N + 'IMG_3415.MOV', t0=1.0, t1=1.9, vol=M, z=(1.0, 1.2), c=(0.5, 0.6)),                     # 8 록펠러 트리
             dict(src=G3N + 'IMG_3418.MOV', t0=2.0, t1=3.8, vol=M, spd=2.0, z=(1.05, 1.05)),                        # 9 버스 창밖 빨리
             dict(src=G3N + 'IMG_3416b.MOV', t0=10.8, t1=12.2, vol=M, z=(1.0, 1.2)),                                # 10 투나잇쇼 앞
             dict(src=G3 + 'IMG_3427.MOV', t0=1.0, t1=2.2, vol=M, z=(1.0, 1.15), c=(0.3, 0.6), c2=(0.6, 0.6)),      # 11 공연장 세팅
             dict(src=G3 + 'IMG_3427.MOV', t0=6.2, t1=7.9, vol=M, z=(1.15, 1.4), c=(0.6, 0.6)),                     # 12 배우 장난
             dict(src=G3 + 'IMG_3428.MOV', t0=262.0, t1=266.4, z=(1.05, 1.5), c=(0.3, 0.35)),                       # 13 현장 목소리: 성탄이란… 기쁨
             dict(src=G3 + 'IMG_3440.MOV', t0=100.0, t1=130.0, vol=M, spd=15.0, z=(1.0, 1.15)),                     # 14 피아노 빨리 감기
             dict(src=G3 + 'IMG_3438.MOV', t0=3.0, t1=4.2, vol=M, z=(1.2, 1.0)),                                    # 15 무대 줌아웃
             dict(src=G3 + 'IMG_5420.MOV', t0=8.0, t1=10.4, vol=M, z=(1.0, 1.3), c=(0.5, 0.4)),                     # 16 정장 대기실 펀치인
             dict(src=G3 + 'IMG_8590.MOV', t0=5.0, t1=6.0, vol=M, z=(1.15, 1.25)),                                  # 17 4편 예고: 공연
             dict(src=G3 + 'IMG_8599.MOV', t0=2.3, t1=4.8, vol=M, z=(1.0, 1.1))]                                    # 18 만석 객석 + 끝 문구
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    N = [((2, 2), '새벽 4시에 잠든 트리오.', None),
         ((3, 3), '리허설은 오전 10시 반이었는데…', None),
         ((4, 5), '결국 12시에 허겁지겁 시작.', None),
         ((6, 7), '오후, 첼리스트 은애는', None),
         ((8, 10), '맨해튼에서 찬희와 공연장으로.', None),
         ((11, 12), '4시 반, 공연장은 세팅과 리허설 중.', None),
         ((14, 15), '저녁, 무대가 채워진다.', None),
         ((16, 16), '그리고, 정장을 입는다.', None)]
    T = [dict(png=text_png('e3f_tease', ['"지금 시간이 몇 시지?"'], 1250, size=96, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('e3f_rw', ['◀◀  그날 아침'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('e3f_hook', ['귀갓길 다음 날,', ('공연 당일 아침', YEL)], 380, size=76), a=e[2], b=e[4], fi=0.1),
         dict(png=label('e3c', 3), a=e[2], b=e[17], fi=0.1, fo=0.01)]
    NAR = []
    for k, ((c0, c1), l1, l2) in enumerate(N):
        a, b = e[c0] + 0.1, e[c1 + 1] - 0.08
        T.append(dict(png=nar(f'e3f_n{k}', [l1] + ([l2] if l2 else []), y=1250), a=a, b=b))
        NAR.append((a, b, l1 + (' ' + l2 if l2 else '')))
    ST3 = ['집', '맨해튼', '공연장', '대기실']
    R = lambda n, pos, a, b: dict(png=route_png(n, pos, stops=ST3), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('e3f_r0', 0.0, e[4], e[6]), R('e3f_r1', 1.0, e[6], e[11]), R('e3f_r2', 2.0, e[11], e[16]), R('e3f_r3', 3.0, e[16], e[17])]
    T += [dict(png=stamp_png('e3f_t1', '낮 12:39 · 집'), a=e[3], b=e[4]),
          dict(png=text_png('e3f_pop', ['12:00'], 700, size=150, color=YEL), a=e[4] + 0.15, b=e[5], fi=0.04),
          dict(png=stamp_png('e3f_t2', '오후 2:55 · 맨해튼'), a=e[6], b=e[11]),
          dict(png=stamp_png('e3f_t3', '오후 4:25 · 공연장'), a=e[11], b=e[13]),
          dict(png=stamp_png('e3f_t4', '오후 4:36 · 리허설'), a=e[13], b=e[14]),
          dict(png=stamp_png('e3f_t5', '저녁 7:13'), a=e[14], b=e[16]),
          dict(png=stamp_png('e3f_t6', '저녁 7:43 · 대기실'), a=e[16], b=e[17]),
          dict(png=stamp_png('e3f_t7', '그날 밤'), a=e[17], b=tot),
          dict(png=text_png('e3f_ff', ['▶▶ x15'], 760, size=70, font=FM, stroke=6), a=e[14], b=e[15], fi=0.03),
          dict(png=text_png('e3f_s1', ['"지혜에게 성탄이란?"'], 1250, size=88), a=e[13] + 0.3, b=e[13] + 3.0),
          dict(png=text_png('e3f_s2', ['"기쁨"'], 1230, size=140, color=YEL), a=e[13] + 3.0, b=e[14], fi=0.04),
          dict(png=text_png('e3f_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 2.5, b=tot)]
    render('20261215_메누하_귀갓길 3편_v6_자막판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[13] - 0.2, e[14] - 0.1)))
    with open(OUT + '20261215_메누하_귀갓길 3편_나레이션 대본_v6_복사용.txt', 'w') as f:
        f.write('\n'.join(t for _, _, t in NAR) + '\n')


def ep3_v7():
    """3편 v7(12/14): 대표 "맨해튼 풍경은 빨리감기 금지, 사람을 모으는 장치" → 맨해튼 5컷 원래 속도, 컷당 1.2~1.6초로 늘리고 부드러운 패닝. 이하 v6:: 대표 "아까 앞 장면(지금 시간이 몇 시지? → 되감기) 좋았다" → v4 앞부분 복원하되 글은 한 번에 하나씩: 미리보기엔 대사만, 되감기 "◀◀ 그날 아침", 이어서 v5식 위쪽 상황 문구 + 한 줄 나레이션. 이하 v4:: 앞부분 글자 줄임(나레이션 한 줄씩, 위쪽 훅 한 줄·되감기까지만), 1·2편과 같은 요소로 통일(2편 경로 바 → 3편 장소 바 집→맨해튼→공연장→대기실). 이하 v3:: 대표 피드백 '컷이 차분하다, 브이로그형 릴스니까 더 재밌게, 화면 무빙 더 액티브하게'.
    컷 1~2초로 쪼갬, 펀치인 줌·패닝, 맨해튼 몽타주 5컷, 피아노 빨리 감기, '12:00' 팝. 타임라인은 v2와 같음."""
    M = 0.0
    clips = [dict(src=G3 + 'IMG_3428.MOV', t0=22.2, t1=23.45, z=(1.3, 1.55), c=(0.15, 0.85)),                       # 0 미리보기(현장 목소리)
             dict(src=G3 + 'IMG_3428.MOV', t0=8.0, t1=20.0, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.3, 1.3), c=(0.15, 0.85)),  # 1 되감기
             dict(src=G3 + 'IMG_3416.MOV', t0=0.3, t1=2.0, vol=M, z=(1.0, 1.28), c=(0.45, 0.3)),                     # 2 연습 펀치인
             dict(src=G3 + 'IMG_3416.MOV', t0=2.8, t1=4.6, vol=M, z=(1.3, 1.1), c=(0.2, 0.3), c2=(0.7, 0.4)),       # 3 패닝
             dict(src=G3 + 'IMG_3417.MOV', t0=4.3, t1=5.3, vol=M, z=(1.0, 1.4), c=(0.5, 0.4)),                      # 4 악보 줌
             dict(src=G3 + 'IMG_3417.MOV', t0=9.5, t1=11.0, vol=M, z=(1.25, 1.05), c=(0.3, 0.5), c2=(0.6, 0.6)),    # 5 키보드·첼로
             dict(src=G3N + 'IMG_3410.MOV', t0=3.0, t1=4.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.5), c2=(0.5, 0.35)),     # 6 5번가 인파
             dict(src=G3N + 'IMG_3411.MOV', t0=0.8, t1=2.4, vol=M, z=(1.15, 1.0), c=(0.5, 0.1), c2=(0.5, 0.5)),     # 7 깃발 거리(위에서 아래로)
             dict(src=G3N + 'IMG_3415.MOV', t0=0.8, t1=2.4, vol=M, z=(1.0, 1.12), c=(0.5, 0.6)),                    # 8 록펠러 트리
             dict(src=G3N + 'IMG_3418.MOV', t0=2.0, t1=3.4, vol=M, z=(1.05, 1.05), c=(0.3, 0.5), c2=(0.7, 0.5)),    # 9 버스 창밖(원래 속도)
             dict(src=G3N + 'IMG_3416b.MOV', t0=10.8, t1=12.4, vol=M, z=(1.0, 1.12)),                               # 10 투나잇쇼 앞
             dict(src=G3 + 'IMG_3427.MOV', t0=1.0, t1=2.2, vol=M, z=(1.0, 1.15), c=(0.3, 0.6), c2=(0.6, 0.6)),      # 11 공연장 세팅
             dict(src=G3 + 'IMG_3427.MOV', t0=6.2, t1=7.9, vol=M, z=(1.15, 1.4), c=(0.6, 0.6)),                     # 12 배우 장난
             dict(src=G3 + 'IMG_3428.MOV', t0=262.0, t1=266.4, z=(1.05, 1.5), c=(0.3, 0.35)),                       # 13 현장 목소리: 성탄이란… 기쁨
             dict(src=G3 + 'IMG_3440.MOV', t0=100.0, t1=130.0, vol=M, spd=15.0, z=(1.0, 1.15)),                     # 14 피아노 빨리 감기
             dict(src=G3 + 'IMG_3438.MOV', t0=3.0, t1=4.2, vol=M, z=(1.2, 1.0)),                                    # 15 무대 줌아웃
             dict(src=G3 + 'IMG_5420.MOV', t0=8.0, t1=10.4, vol=M, z=(1.0, 1.3), c=(0.5, 0.4)),                     # 16 정장 대기실 펀치인
             dict(src=G3 + 'IMG_8590.MOV', t0=5.0, t1=6.0, vol=M, z=(1.15, 1.25)),                                  # 17 4편 예고: 공연
             dict(src=G3 + 'IMG_8599.MOV', t0=2.3, t1=4.8, vol=M, z=(1.0, 1.1))]                                    # 18 만석 객석 + 끝 문구
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    N = [((2, 2), '새벽 4시에 잠든 트리오.', None),
         ((3, 3), '리허설은 오전 10시 반이었는데…', None),
         ((4, 5), '결국 12시에 허겁지겁 시작.', None),
         ((6, 7), '오후, 첼리스트 은애는', None),
         ((8, 10), '맨해튼에서 찬희와 공연장으로.', None),
         ((11, 12), '4시 반, 공연장은 세팅과 리허설 중.', None),
         ((14, 15), '저녁, 무대가 채워진다.', None),
         ((16, 16), '그리고, 정장을 입는다.', None)]
    T = [dict(png=text_png('e3g_tease', ['"지금 시간이 몇 시지?"'], 1250, size=96, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('e3g_rw', ['◀◀  그날 아침'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('e3g_hook', ['귀갓길 다음 날,', ('공연 당일 아침', YEL)], 380, size=76), a=e[2], b=e[4], fi=0.1),
         dict(png=label('e3c', 3), a=e[2], b=e[17], fi=0.1, fo=0.01)]
    NAR = []
    for k, ((c0, c1), l1, l2) in enumerate(N):
        a, b = e[c0] + 0.1, e[c1 + 1] - 0.08
        T.append(dict(png=nar(f'e3g_n{k}', [l1] + ([l2] if l2 else []), y=1250), a=a, b=b))
        NAR.append((a, b, l1 + (' ' + l2 if l2 else '')))
    ST3 = ['집', '맨해튼', '공연장', '대기실']
    R = lambda n, pos, a, b: dict(png=route_png(n, pos, stops=ST3), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('e3g_r0', 0.0, e[4], e[6]), R('e3g_r1', 1.0, e[6], e[11]), R('e3g_r2', 2.0, e[11], e[16]), R('e3g_r3', 3.0, e[16], e[17])]
    T += [dict(png=stamp_png('e3g_t1', '낮 12:39 · 집'), a=e[3], b=e[4]),
          dict(png=text_png('e3g_pop', ['12:00'], 700, size=150, color=YEL), a=e[4] + 0.15, b=e[5], fi=0.04),
          dict(png=stamp_png('e3g_t2', '오후 2:55 · 맨해튼'), a=e[6], b=e[11]),
          dict(png=stamp_png('e3g_t3', '오후 4:25 · 공연장'), a=e[11], b=e[13]),
          dict(png=stamp_png('e3g_t4', '오후 4:36 · 리허설'), a=e[13], b=e[14]),
          dict(png=stamp_png('e3g_t5', '저녁 7:13'), a=e[14], b=e[16]),
          dict(png=stamp_png('e3g_t6', '저녁 7:43 · 대기실'), a=e[16], b=e[17]),
          dict(png=stamp_png('e3g_t7', '그날 밤'), a=e[17], b=tot),
          dict(png=text_png('e3g_ff', ['▶▶ x15'], 760, size=70, font=FM, stroke=6), a=e[14], b=e[15], fi=0.03),
          dict(png=text_png('e3g_s1', ['"지혜에게 성탄이란?"'], 1250, size=88), a=e[13] + 0.3, b=e[13] + 3.0),
          dict(png=text_png('e3g_s2', ['"기쁨"'], 1230, size=140, color=YEL), a=e[13] + 3.0, b=e[14], fi=0.04),
          dict(png=text_png('e3g_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 2.5, b=tot)]
    render('20261215_메누하_귀갓길 3편_v7_자막판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[13] - 0.2, e[14] - 0.1)))
    with open(OUT + '20261215_메누하_귀갓길 3편_나레이션 대본_v7_복사용.txt', 'w') as f:
        f.write('\n'.join(t for _, _, t in NAR) + '\n')


def ep3_v9():
    """3편 v9(12/15): 대표 나레이션(ElevenLabs) 입힘. 장면 길이를 나레이션 줄에 맞추고 자막도 목소리 타이밍에 맞춤, 속도 변경 없음, 48kHz. 이하 v8: 대표 "마지막 관객 장면 더 클로즈업, 사람 많아 보이게" → 8599 확대해 객석만 꽉 차게. 이하 v7:: 대표 "맨해튼 풍경은 빨리감기 금지, 사람을 모으는 장치" → 맨해튼 5컷 원래 속도, 컷당 1.2~1.6초로 늘리고 부드러운 패닝. 이하 v6:: 대표 "아까 앞 장면(지금 시간이 몇 시지? → 되감기) 좋았다" → v4 앞부분 복원하되 글은 한 번에 하나씩: 미리보기엔 대사만, 되감기 "◀◀ 그날 아침", 이어서 v5식 위쪽 상황 문구 + 한 줄 나레이션. 이하 v4:: 앞부분 글자 줄임(나레이션 한 줄씩, 위쪽 훅 한 줄·되감기까지만), 1·2편과 같은 요소로 통일(2편 경로 바 → 3편 장소 바 집→맨해튼→공연장→대기실). 이하 v3:: 대표 피드백 '컷이 차분하다, 브이로그형 릴스니까 더 재밌게, 화면 무빙 더 액티브하게'.
    컷 1~2초로 쪼갬, 펀치인 줌·패닝, 맨해튼 몽타주 5컷, 피아노 빨리 감기, '12:00' 팝. 타임라인은 v2와 같음."""
    M = 0.0
    clips = [dict(src=G3 + 'IMG_3428.MOV', t0=22.2, t1=23.45, z=(1.3, 1.55), c=(0.15, 0.85)),                       # 0 미리보기(현장 목소리)
             dict(src=G3 + 'IMG_3428.MOV', t0=8.0, t1=20.0, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.3, 1.3), c=(0.15, 0.85)),  # 1 되감기
             dict(src=G3 + 'IMG_3416.MOV', t0=0.3, t1=2.4, vol=M, z=(1.0, 1.28), c=(0.45, 0.3)),                     # 2 연습 펀치인
             dict(src=G3 + 'IMG_3416.MOV', t0=2.4, t1=4.9, vol=M, z=(1.3, 1.1), c=(0.2, 0.3), c2=(0.7, 0.4)),       # 3 패닝
             dict(src=G3 + 'IMG_3417.MOV', t0=4.3, t1=5.3, vol=M, z=(1.0, 1.4), c=(0.5, 0.4)),                      # 4 악보 줌
             dict(src=G3 + 'IMG_3417.MOV', t0=9.5, t1=12.1, vol=M, z=(1.25, 1.05), c=(0.3, 0.5), c2=(0.6, 0.6)),    # 5 키보드·첼로
             dict(src=G3N + 'IMG_3410.MOV', t0=3.0, t1=4.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.5), c2=(0.5, 0.35)),     # 6 5번가 인파
             dict(src=G3N + 'IMG_3411.MOV', t0=0.8, t1=2.4, vol=M, z=(1.15, 1.0), c=(0.5, 0.1), c2=(0.5, 0.5)),     # 7 깃발 거리(위에서 아래로)
             dict(src=G3N + 'IMG_3415.MOV', t0=0.8, t1=2.4, vol=M, z=(1.0, 1.12), c=(0.5, 0.6)),                    # 8 록펠러 트리
             dict(src=G3N + 'IMG_3418.MOV', t0=2.0, t1=3.4, vol=M, z=(1.05, 1.05), c=(0.3, 0.5), c2=(0.7, 0.5)),    # 9 버스 창밖(원래 속도)
             dict(src=G3N + 'IMG_3416b.MOV', t0=10.8, t1=12.4, vol=M, z=(1.0, 1.12)),                               # 10 투나잇쇼 앞
             dict(src=G3 + 'IMG_3427.MOV', t0=1.0, t1=2.2, vol=M, z=(1.0, 1.15), c=(0.3, 0.6), c2=(0.6, 0.6)),      # 11 공연장 세팅
             dict(src=G3 + 'IMG_3427.MOV', t0=6.2, t1=8.4, vol=M, z=(1.15, 1.4), c=(0.6, 0.6)),                     # 12 배우 장난
             dict(src=G3 + 'IMG_3428.MOV', t0=262.0, t1=266.4, z=(1.05, 1.5), c=(0.3, 0.35)),                       # 13 현장 목소리: 성탄이란… 기쁨
             dict(src=G3 + 'IMG_3440.MOV', t0=100.0, t1=130.0, vol=M, spd=15.0, z=(1.0, 1.15)),                     # 14 피아노 빨리 감기
             dict(src=G3 + 'IMG_3438.MOV', t0=3.0, t1=4.2, vol=M, z=(1.2, 1.0)),                                    # 15 무대 줌아웃
             dict(src=G3 + 'IMG_5420.MOV', t0=8.0, t1=10.4, vol=M, z=(1.0, 1.3), c=(0.5, 0.4)),                     # 16 정장 대기실 펀치인
             dict(src=G3 + 'IMG_8590.MOV', t0=5.0, t1=6.0, vol=M, z=(1.15, 1.25)),                                  # 17 4편 예고: 공연
             dict(src=G3 + 'IMG_8602.MOV', t0=1.0, t1=3.5, vol=M, z=(1.0, 1.12), c=(0.5, 0.9), c2=(0.5, 0.9))]                                    # 18 만석 객석 + 끝 문구
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    NV = NAR3 = '/tmp/claude-0/s/967157151719/scratchpad/gw/nar3/'
    L = [(2, 0.15), (3, 0.1), (5, 0.1), (6, 0.15), (11, 0.1), (14, 0.1), (16, 0.1)]
    LEN = [1.85, 3.20, 2.35, 4.19, 3.17, 2.05, 1.92]
    st = [e[c] + d for c, d in L]
    narpos = [(NV + f'L{k}.wav', st[k]) for k in range(7)]
    CAP = [(st[0], st[0] + LEN[0], '새벽 4시에 잠든 트리오.'),
           (st[1], st[1] + LEN[1], '리허설은 오전 10시 반이었는데…'),
           (st[2], st[2] + LEN[2], '결국 12시에 허겁지겁 시작.'),
           (st[3], st[3] + 1.85, '오후, 첼리스트 은애는'),
           (st[3] + 1.85, st[3] + LEN[3], '맨해튼에서 찬희와 공연장으로.'),
           (st[4], st[4] + LEN[4], '4시 반, 공연장은 세팅과 리허설 중.'),
           (st[5], st[5] + LEN[5], '저녁, 무대가 채워진다.'),
           (st[6], st[6] + LEN[6], '그리고, 정장을 입는다.')]
    T = [dict(png=text_png('e3i_tease', ['"지금 시간이 몇 시지?"'], 1250, size=96, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('e3i_rw', ['◀◀  그날 아침'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('e3i_hook', ['귀갓길 다음 날,', ('공연 당일 아침', YEL)], 380, size=76), a=e[2], b=e[3], fi=0.1, fo=0.08),
         dict(png=label('e3c', 3), a=e[2], b=e[17], fi=0.1, fo=0.01)]
    for k, (a, b, t) in enumerate(CAP):
        T.append(dict(png=nar(f'e3i_n{k}', [t], y=1250), a=a, b=min(b + 0.25, CAP[k + 1][0] if k + 1 < len(CAP) else b + 0.25)))
    ST3 = ['집', '맨해튼', '공연장', '대기실']
    R = lambda n, pos, a, b: dict(png=route_png(n, pos, stops=ST3), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('e3i_r0', 0.0, e[4], e[6]), R('e3i_r1', 1.0, e[6], e[11]), R('e3i_r2', 2.0, e[11], e[16]), R('e3i_r3', 3.0, e[16], e[17])]
    T += [dict(png=stamp_png('e3i_t1', '낮 12:39 · 집'), a=e[3], b=e[5]),
          dict(png=text_png('e3i_pop', ['12:00'], 700, size=150, color=YEL), a=e[5] + 0.15, b=e[6], fi=0.04),
          dict(png=stamp_png('e3i_t2', '오후 2:55 · 맨해튼'), a=e[6], b=e[11]),
          dict(png=stamp_png('e3i_t3', '오후 4:25 · 공연장'), a=e[11], b=e[13]),
          dict(png=stamp_png('e3i_t4', '오후 4:36 · 리허설'), a=e[13], b=e[14]),
          dict(png=stamp_png('e3i_t5', '저녁 7:13'), a=e[14], b=e[16]),
          dict(png=stamp_png('e3i_t6', '저녁 7:43 · 대기실'), a=e[16], b=e[17]),
          dict(png=stamp_png('e3i_t7', '그날 밤'), a=e[17], b=tot),
          dict(png=text_png('e3i_ff', ['▶▶ x15'], 760, size=70, font=FM, stroke=6), a=e[14], b=e[15], fi=0.03),
          dict(png=text_png('e3i_s1', ['"지혜에게 성탄이란?"'], 1250, size=88), a=e[13] + 0.3, b=e[13] + 3.0),
          dict(png=text_png('e3i_s2', ['"기쁨"'], 1230, size=140, color=YEL), a=e[13] + 3.0, b=e[14], fi=0.04),
          dict(png=text_png('e3i_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 2.5, b=tot)]
    render('20261215_메누하_귀갓길 3편_v9_음악', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[13] - 0.2, e[14] - 0.1)))
    mix_narration(OUT + '20261215_메누하_귀갓길 3편_v9_음악.mp4', narpos, OUT + '20261215_메누하_귀갓길 3편_v9_완성.mp4')
    json.dump([(pth, t) for pth, t in narpos], open(OUT + 'e3v9_narpos.json', 'w'))



def ep3_v5():
    """3편 v5(12/14): 대표 "앞부분 정신없어서 무슨 말인지 모르겠다" → 미리보기·되감기 빼고 상황부터: 새벽 4시 취침 → 10시 반 리허설 → 12:00 시작. 1편처럼 첫 프레임부터 위쪽 상황 문구. 이하 v4:: 앞부분 글자 줄임(나레이션 한 줄씩, 위쪽 훅 한 줄·되감기까지만), 1·2편과 같은 요소로 통일(2편 경로 바 → 3편 장소 바 집→맨해튼→공연장→대기실). 이하 v3:: 대표 피드백 '컷이 차분하다, 브이로그형 릴스니까 더 재밌게, 화면 무빙 더 액티브하게'.
    컷 1~2초로 쪼갬, 펀치인 줌·패닝, 맨해튼 몽타주 5컷, 피아노 빨리 감기, '12:00' 팝. 타임라인은 v2와 같음."""
    M = 0.0
    clips = [
             dict(src=G3 + 'IMG_3416.MOV', t0=0.3, t1=2.0, vol=M, z=(1.0, 1.28), c=(0.45, 0.3)),                     # 2 연습 펀치인
             dict(src=G3 + 'IMG_3416.MOV', t0=2.8, t1=4.6, vol=M, z=(1.3, 1.1), c=(0.2, 0.3), c2=(0.7, 0.4)),       # 3 패닝
             dict(src=G3 + 'IMG_3417.MOV', t0=4.3, t1=5.3, vol=M, z=(1.0, 1.4), c=(0.5, 0.4)),                      # 4 악보 줌
             dict(src=G3 + 'IMG_3417.MOV', t0=9.5, t1=11.0, vol=M, z=(1.25, 1.05), c=(0.3, 0.5), c2=(0.6, 0.6)),    # 5 키보드·첼로
             dict(src=G3N + 'IMG_3410.MOV', t0=3.0, t1=3.8, vol=M, z=(1.1, 1.25)),                                  # 6 맨해튼 인파
             dict(src=G3N + 'IMG_3411.MOV', t0=1.0, t1=1.8, vol=M, z=(1.25, 1.05), c=(0.5, 0.2), c2=(0.5, 0.6)),    # 7 깃발 거리
             dict(src=G3N + 'IMG_3415.MOV', t0=1.0, t1=1.9, vol=M, z=(1.0, 1.2), c=(0.5, 0.6)),                     # 8 록펠러 트리
             dict(src=G3N + 'IMG_3418.MOV', t0=2.0, t1=3.8, vol=M, spd=2.0, z=(1.05, 1.05)),                        # 9 버스 창밖 빨리
             dict(src=G3N + 'IMG_3416b.MOV', t0=10.8, t1=12.2, vol=M, z=(1.0, 1.2)),                                # 10 투나잇쇼 앞
             dict(src=G3 + 'IMG_3427.MOV', t0=1.0, t1=2.2, vol=M, z=(1.0, 1.15), c=(0.3, 0.6), c2=(0.6, 0.6)),      # 11 공연장 세팅
             dict(src=G3 + 'IMG_3427.MOV', t0=6.2, t1=7.9, vol=M, z=(1.15, 1.4), c=(0.6, 0.6)),                     # 12 배우 장난
             dict(src=G3 + 'IMG_3428.MOV', t0=262.0, t1=266.4, z=(1.05, 1.5), c=(0.3, 0.35)),                       # 13 현장 목소리: 성탄이란… 기쁨
             dict(src=G3 + 'IMG_3440.MOV', t0=100.0, t1=130.0, vol=M, spd=15.0, z=(1.0, 1.15)),                     # 14 피아노 빨리 감기
             dict(src=G3 + 'IMG_3438.MOV', t0=3.0, t1=4.2, vol=M, z=(1.2, 1.0)),                                    # 15 무대 줌아웃
             dict(src=G3 + 'IMG_5420.MOV', t0=8.0, t1=10.4, vol=M, z=(1.0, 1.3), c=(0.5, 0.4)),                     # 16 정장 대기실 펀치인
             dict(src=G3 + 'IMG_8590.MOV', t0=5.0, t1=6.0, vol=M, z=(1.15, 1.25)),                                  # 17 4편 예고: 공연
             dict(src=G3 + 'IMG_8599.MOV', t0=2.3, t1=4.8, vol=M, z=(1.0, 1.1))]                                    # 18 만석 객석 + 끝 문구
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    N = [((0, 0), '새벽 4시에 잠든 트리오.', None),
         ((1, 1), '리허설은 오전 10시 반이었는데…', None),
         ((2, 3), '결국 12시에 허겁지겁 시작.', None),
         ((4, 5), '오후, 첼리스트 은애는', None),
         ((6, 8), '맨해튼에서 찬희와 공연장으로.', None),
         ((9, 10), '4시 반, 공연장은 세팅과 리허설 중.', None),
         ((12, 13), '저녁, 무대가 채워진다.', None),
         ((14, 14), '그리고, 정장을 입는다.', None)]
    T = [dict(png=text_png('e3e_hook', ['귀갓길 다음 날,', ('공연 당일 아침', YEL)], 380, size=76), a=0.0, b=e[2], fi=0.01),
         dict(png=label('e3e', 3), a=e[2], b=e[15], fi=0.1, fo=0.01)]
    NAR = []
    for k, ((c0, c1), l1, l2) in enumerate(N):
        a, b = e[c0] + 0.1, e[c1 + 1] - 0.08
        T.append(dict(png=nar(f'e3e_n{k}', [l1] + ([l2] if l2 else []), y=1250), a=a, b=b))
        NAR.append((a, b, l1 + (' ' + l2 if l2 else '')))
    ST3 = ['집', '맨해튼', '공연장', '대기실']
    R = lambda n, pos, a, b: dict(png=route_png(n, pos, stops=ST3), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('e3e_r0', 0.0, e[2], e[4]), R('e3e_r1', 1.0, e[4], e[9]), R('e3e_r2', 2.0, e[9], e[14]), R('e3e_r3', 3.0, e[14], e[15])]
    T += [dict(png=stamp_png('e3e_t1', '낮 12:39 · 집'), a=e[2], b=e[4]),
          dict(png=text_png('e3e_pop', ['12:00'], 700, size=150, color=YEL), a=e[2] + 0.15, b=e[3], fi=0.04),
          dict(png=stamp_png('e3e_t2', '오후 2:55 · 맨해튼'), a=e[4], b=e[9]),
          dict(png=stamp_png('e3e_t3', '오후 4:25 · 공연장'), a=e[9], b=e[11]),
          dict(png=stamp_png('e3e_t4', '오후 4:36 · 리허설'), a=e[11], b=e[12]),
          dict(png=stamp_png('e3e_t5', '저녁 7:13'), a=e[12], b=e[14]),
          dict(png=stamp_png('e3e_t6', '저녁 7:43 · 대기실'), a=e[14], b=e[15]),
          dict(png=stamp_png('e3e_t7', '그날 밤'), a=e[15], b=tot),
          dict(png=text_png('e3e_ff', ['▶▶ x15'], 760, size=70, font=FM, stroke=6), a=e[12], b=e[13], fi=0.03),
          dict(png=text_png('e3e_s1', ['"지혜에게 성탄이란?"'], 1250, size=88), a=e[11] + 0.3, b=e[11] + 3.0),
          dict(png=text_png('e3e_s2', ['"기쁨"'], 1230, size=140, color=YEL), a=e[11] + 3.0, b=e[12], fi=0.04),
          dict(png=text_png('e3e_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 2.5, b=tot)]
    render('20261215_메누하_귀갓길 3편_v5_자막판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=0.0, vol=0.5, voice=1.0, mute=(e[11] - 0.2, e[12] - 0.1)))
    with open(OUT + '20261215_메누하_귀갓길 3편_나레이션 대본_v5_복사용.txt', 'w') as f:
        f.write('\n'.join(t for _, _, t in NAR) + '\n')


def ep3_v13():
    """3편 v13(12/15): 대표 "기침소리 어디 감?" → 나레이션 기침 복원, "중간 신실님·지혜 이야기 너무 길다" → 현장 목소리 장면 4개로 줄임(얼빡샷·연출님·6:43 뺌). 이하 v12: 나레이션 3차(4시 반 줄 포함) + 대표 "아침 리허설 장면 조금 지루" → 아침 컷을 바이올린·악보·패닝·첼리스트로 빠르게. 이하 v11: v10 + 대표 나레이션(ElevenLabs 2차, 웃음 포함) 입힘, 장면을 나레이션 길이에 맞춤, 48kHz. 이하 v10: 대표 "스토리가 약하다, 더 다양해야" → 리허설 대혼란 구성. 찬희 줄리어드 리사이틀 후 기차로 귀환(대표 확인),
    현장 목소리 장면 추가: 누나 먼저 해 x3 / 조금 더 빨리? / 후주가 언제 나와요? / 기쁨 / 얼빡샷 / 연출님에게 성탄이란 / 6:43 무대. 자막판(나레이션 대본 새로)."""
    M = 0.0
    S, N_ = G3, G3N
    clips = [dict(src=S + 'IMG_3428.MOV', t0=22.2, t1=23.45, z=(1.3, 1.55), c=(0.15, 0.85)),                        # 0 미리보기
             dict(src=S + 'IMG_3428.MOV', t0=8.0, t1=20.0, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.3, 1.3), c=(0.15, 0.85)),  # 1
             dict(src=S + 'IMG_3416.MOV', t0=0.3, t1=1.4, vol=M, z=(1.0, 1.3), c=(0.45, 0.3)),                       # 2 바이올린 펀치인
             dict(src=S + 'IMG_3417.MOV', t0=1.0, t1=2.0, vol=M, z=(1.0, 1.35), c=(0.5, 0.4)),                        # 3 악보 줌
             dict(src=S + 'IMG_3416.MOV', t0=2.0, t1=4.9, vol=M, z=(1.35, 1.15), c=(0.2, 0.3), c2=(0.7, 0.4)),        # 4 패닝
             dict(src=S + 'IMG_3417.MOV', t0=12.2, t1=15.8, vol=M, z=(1.0, 1.3), c=(0.5, 0.25)),                      # 5 첼리스트 12:00
             dict(src=N_ + 'IMG_3410.MOV', t0=3.0, t1=4.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.5), c2=(0.5, 0.35)),        # 6 맨해튼
             dict(src=N_ + 'IMG_3415.MOV', t0=0.8, t1=2.4, vol=M, z=(1.0, 1.12), c=(0.5, 0.6)),                       # 7 트리
             dict(src=N_ + 'IMG_3418.MOV', t0=2.0, t1=3.4, vol=M, z=(1.05, 1.05), c=(0.3, 0.5), c2=(0.7, 0.5)),       # 8 버스
             dict(src=N_ + 'IMG_4682.MOV', t0=0.5, t1=3.0, vol=M, z=(1.0, 1.25), c=(0.5, 0.45)),                      # 9 찬희 악보
             dict(src=N_ + 'IMG_4686.MOV', t0=1.0, t1=3.6, vol=M, z=(1.05, 1.15), c=(0.5, 0.5), c2=(0.6, 0.5)),       # 10 기차
             dict(src=S + 'IMG_3427.MOV', t0=1.0, t1=4.2, vol=M, z=(1.0, 1.15), c=(0.3, 0.6), c2=(0.6, 0.6)),         # 11 공연장 세팅
             dict(src=S + 'IMG_3428.MOV', t0=2.85, t1=5.3, z=(1.1, 1.3), c=(0.4, 0.5)),                                # 12 누나 먼저 해
             dict(src=S + 'IMG_3428.MOV', t0=120.1, t1=122.6, z=(1.1, 1.3), c=(0.4, 0.5)),                            # 13 조금 더 빨리?
             dict(src=S + 'IMG_3428.MOV', t0=415.8, t1=418.3, z=(1.1, 1.3), c=(0.4, 0.5)),                            # 14 후주가 언제
             dict(src=S + 'IMG_3428.MOV', t0=262.85, t1=266.0, z=(1.05, 1.5), c=(0.3, 0.35)),                          # 15 기쁨
             dict(src=S + 'IMG_3440.MOV', t0=100.0, t1=130.0, vol=M, spd=15.0, z=(1.0, 1.15)),                        # 19 피아노 x15
             dict(src=S + 'IMG_3438.MOV', t0=3.0, t1=4.2, vol=M, z=(1.2, 1.0)),                                       # 20 무대
             dict(src=S + 'IMG_5420.MOV', t0=8.0, t1=10.4, vol=M, z=(1.0, 1.3), c=(0.5, 0.4)),                        # 21 정장
             dict(src=S + 'IMG_8590.MOV', t0=5.0, t1=6.0, vol=M, z=(1.15, 1.25)),                                     # 22 예고
             dict(src=S + 'IMG_8602.MOV', t0=1.0, t1=3.5, vol=M, z=(1.0, 1.12), c=(0.5, 0.9), c2=(0.5, 0.9))]         # 23 객석
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    NV = '/tmp/claude-0/s/967157151719/scratchpad/gw/nar3d/'
    G = [2, 4, 5, 6, 9, 10, 11, 16, 18]
    LEN = [1.95, 3.67, 2.43, 3.10, 2.07, 2.12, 2.95, 1.88, 1.75]
    TXT = ['새벽 4시에 잠든 트리오.', '리허설은 오전 10시 반이었는데…', '결국 12시에 허겁지겁 시작.', '오후, 첼리스트 은애는 맨해튼에서.',
           '찬희는 줄리어드 솔로 리사이틀.', '끝나자마자 기차로 공연장까지.', '4시 반, 공연장은 세팅과 리허설 중.', '저녁, 무대가 채워진다.', '그리고, 정장을 입는다.']
    st = [e[c] + {2: 0.05, 5: 0.95}.get(c, 0.1) for c in G]
    narpos = [(NV + f'L{k}.wav', st[k]) for k in range(len(G))]
    # 현장 목소리 자막: (클립, 클립 안 시작, 끝, 문구, 색)
    LIVE = [(12, 0.0, 1.1, '"누나 먼저 해"', None), (12, 1.1, 2.45, '"누나 먼저 하라고"', YEL),
            (13, 0.2, 1.8, '"조금 더 빨리 나와줄 수 있어요?"', None), (13, 1.8, 2.5, '"조금 더 빨리?"', YEL),
            (14, 0.1, 1.2, '"고요한 밤, 거룩한 밤…"', None), (14, 1.2, 2.5, '"후주가 언제 나와요?"', YEL),
            (15, 0.1, 1.8, '"지혜에게 성탄이란?"', None), (15, 1.8, 3.15, '"기쁨"', YEL)]
    T = [dict(png=text_png('e3n_tease', ['"지금 시간이 몇 시지?"'], 1250, size=96, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('e3n_rw', ['◀◀  그날 아침'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('e3n_hook', ['귀갓길 다음 날,', ('공연 당일 아침', YEL)], 380, size=76), a=e[2], b=e[3], fi=0.1, fo=0.08),
         dict(png=label('e3n', 3), a=e[2], b=e[19], fi=0.1, fo=0.01),
         dict(png=text_png('e3n_chaos', [('리허설 대혼란', YEL)], 700, size=110), a=e[12], b=e[12] + 1.0, fi=0.04, fo=0.08)]
    NAR = TXT
    for k in range(len(G)):
        T.append(dict(png=nar(f'e3n_n{k}', [TXT[k]], y=1250), a=st[k], b=min(st[k] + LEN[k] + 0.25, st[k + 1] if k + 1 < len(G) else tot)))
    for k, (ci, a0, b0, t, col) in enumerate(LIVE):
        sz = 120 if t == '"기쁨"' else 84
        T.append(dict(png=text_png(f'e3n_l{k}', [t], 1250, size=sz, **({'color': col} if col else {})), a=e[ci] + a0, b=min(e[ci] + b0, e[ci + 1]), fi=0.03, fo=0.03))
    ST3 = ['집', '맨해튼', '공연장', '대기실']
    R = lambda n, pos, a, b: dict(png=route_png(n, pos, stops=ST3), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('e3n_r0', 0.0, e[3], e[6]), R('e3n_r1', 1.0, e[6], e[11]), R('e3n_r2', 2.0, e[11], e[18]), R('e3n_r3', 3.0, e[18], e[19])]
    T += [dict(png=stamp_png('e3n_t1', '낮 12:39 · 집'), a=e[3], b=e[5]),
          dict(png=text_png('e3n_pop', ['12:00'], 700, size=150, color=YEL), a=e[5] + 0.15, b=e[6], fi=0.04),
          dict(png=stamp_png('e3n_t2', '오후 2:55 · 맨해튼'), a=e[6], b=e[9]),
          dict(png=stamp_png('e3n_t3', '오후 4:25 · 공연장'), a=e[11], b=e[12]),
          dict(png=stamp_png('e3n_t4', '오후 4:36 · 리허설'), a=e[12] + 1.0, b=e[16]),
          dict(png=stamp_png('e3n_t6', '저녁 7:13'), a=e[16], b=e[18]),
          dict(png=stamp_png('e3n_t7', '저녁 7:43 · 대기실'), a=e[18], b=e[19]),
          dict(png=stamp_png('e3n_t8', '그날 밤'), a=e[19], b=tot),
          dict(png=text_png('e3n_ff', ['▶▶ x15'], 760, size=70, font=FM, stroke=6), a=e[16], b=e[17], fi=0.03),
          dict(png=text_png('e3n_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 2.5, b=tot)]
    render('20261215_메누하_귀갓길 3편_v13_음악', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[12] - 0.2, e[16] - 0.1)))
    mix_narration(OUT + '20261215_메누하_귀갓길 3편_v13_음악.mp4', narpos, OUT + '20261215_메누하_귀갓길 3편_v13_완성.mp4')
    print('tot', round(tot, 2), [round(x, 2) for x in e])


def ep3_v12():
    """3편 v12(12/15): 나레이션 3차(4시 반 줄 포함) + 대표 "아침 리허설 장면 조금 지루" → 아침 컷을 바이올린·악보·패닝·첼리스트로 빠르게. 이하 v11: v10 + 대표 나레이션(ElevenLabs 2차, 웃음 포함) 입힘, 장면을 나레이션 길이에 맞춤, 48kHz. 이하 v10: 대표 "스토리가 약하다, 더 다양해야" → 리허설 대혼란 구성. 찬희 줄리어드 리사이틀 후 기차로 귀환(대표 확인),
    현장 목소리 장면 추가: 누나 먼저 해 x3 / 조금 더 빨리? / 후주가 언제 나와요? / 기쁨 / 얼빡샷 / 연출님에게 성탄이란 / 6:43 무대. 자막판(나레이션 대본 새로)."""
    M = 0.0
    S, N_ = G3, G3N
    clips = [dict(src=S + 'IMG_3428.MOV', t0=22.2, t1=23.45, z=(1.3, 1.55), c=(0.15, 0.85)),                        # 0 미리보기
             dict(src=S + 'IMG_3428.MOV', t0=8.0, t1=20.0, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.3, 1.3), c=(0.15, 0.85)),  # 1
             dict(src=S + 'IMG_3416.MOV', t0=0.3, t1=1.4, vol=M, z=(1.0, 1.3), c=(0.45, 0.3)),                       # 2 바이올린 펀치인
             dict(src=S + 'IMG_3417.MOV', t0=1.0, t1=2.0, vol=M, z=(1.0, 1.35), c=(0.5, 0.4)),                        # 3 악보 줌
             dict(src=S + 'IMG_3416.MOV', t0=2.0, t1=4.9, vol=M, z=(1.35, 1.15), c=(0.2, 0.3), c2=(0.7, 0.4)),        # 4 패닝
             dict(src=S + 'IMG_3417.MOV', t0=12.8, t1=15.8, vol=M, z=(1.0, 1.3), c=(0.5, 0.25)),                      # 5 첼리스트 12:00
             dict(src=N_ + 'IMG_3410.MOV', t0=3.0, t1=4.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.5), c2=(0.5, 0.35)),        # 6 맨해튼
             dict(src=N_ + 'IMG_3415.MOV', t0=0.8, t1=2.4, vol=M, z=(1.0, 1.12), c=(0.5, 0.6)),                       # 7 트리
             dict(src=N_ + 'IMG_3418.MOV', t0=2.0, t1=3.4, vol=M, z=(1.05, 1.05), c=(0.3, 0.5), c2=(0.7, 0.5)),       # 8 버스
             dict(src=N_ + 'IMG_4682.MOV', t0=0.5, t1=3.0, vol=M, z=(1.0, 1.25), c=(0.5, 0.45)),                      # 9 찬희 악보
             dict(src=N_ + 'IMG_4686.MOV', t0=1.0, t1=3.6, vol=M, z=(1.05, 1.15), c=(0.5, 0.5), c2=(0.6, 0.5)),       # 10 기차
             dict(src=S + 'IMG_3427.MOV', t0=1.0, t1=4.2, vol=M, z=(1.0, 1.15), c=(0.3, 0.6), c2=(0.6, 0.6)),         # 11 공연장 세팅
             dict(src=S + 'IMG_3428.MOV', t0=2.0, t1=5.4, z=(1.1, 1.3), c=(0.4, 0.5)),                                # 12 누나 먼저 해
             dict(src=S + 'IMG_3428.MOV', t0=120.1, t1=122.6, z=(1.1, 1.3), c=(0.4, 0.5)),                            # 13 조금 더 빨리?
             dict(src=S + 'IMG_3428.MOV', t0=415.8, t1=418.3, z=(1.1, 1.3), c=(0.4, 0.5)),                            # 14 후주가 언제
             dict(src=S + 'IMG_3428.MOV', t0=262.7, t1=266.0, z=(1.05, 1.5), c=(0.3, 0.35)),                          # 15 기쁨
             dict(src=S + 'IMG_3428.MOV', t0=270.4, t1=274.3, z=(1.2, 1.4), c=(0.3, 0.4)),                            # 16 얼빡샷
             dict(src=S + 'IMG_3428.MOV', t0=279.3, t1=284.0, z=(1.1, 1.35), c=(0.4, 0.4)),                           # 17 연출님
             dict(src=S + 'IMG_3429.MOV', t0=0.0, t1=1.7, z=(1.0, 1.15)),                                             # 18 6:43 무대
             dict(src=S + 'IMG_3440.MOV', t0=100.0, t1=130.0, vol=M, spd=15.0, z=(1.0, 1.15)),                        # 19 피아노 x15
             dict(src=S + 'IMG_3438.MOV', t0=3.0, t1=4.2, vol=M, z=(1.2, 1.0)),                                       # 20 무대
             dict(src=S + 'IMG_5420.MOV', t0=8.0, t1=10.4, vol=M, z=(1.0, 1.3), c=(0.5, 0.4)),                        # 21 정장
             dict(src=S + 'IMG_8590.MOV', t0=5.0, t1=6.0, vol=M, z=(1.15, 1.25)),                                     # 22 예고
             dict(src=S + 'IMG_8602.MOV', t0=1.0, t1=3.5, vol=M, z=(1.0, 1.12), c=(0.5, 0.9), c2=(0.5, 0.9))]         # 23 객석
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    NV = '/tmp/claude-0/s/967157151719/scratchpad/gw/nar3c/'
    G = [2, 4, 5, 6, 9, 10, 11, 19, 21]
    LEN = [1.95, 2.77, 2.88, 3.10, 2.07, 2.12, 2.95, 1.88, 1.75]
    TXT = ['새벽 4시에 잠든 트리오.', '리허설은 오전 10시 반이었는데…', '결국 12시에 허겁지겁 시작.', '오후, 첼리스트 은애는 맨해튼에서.',
           '찬희는 줄리어드 솔로 리사이틀.', '끝나자마자 기차로 공연장까지.', '4시 반, 공연장은 세팅과 리허설 중.', '저녁, 무대가 채워진다.', '그리고, 정장을 입는다.']
    st = [e[c] + (0.05 if c == 2 else 0.1) for c in G]
    narpos = [(NV + f'L{k}.wav', st[k]) for k in range(len(G))]
    # 현장 목소리 자막: (클립, 클립 안 시작, 끝, 문구, 색)
    LIVE = [(12, 0.1, 1.0, '"누나 먼저 해"', None), (12, 1.0, 2.0, '"누나 먼저 해"', None), (12, 2.0, 3.4, '"누나 먼저 하라고"', YEL),
            (13, 0.2, 1.8, '"조금 더 빨리 나와줄 수 있어요?"', None), (13, 1.8, 2.5, '"조금 더 빨리?"', YEL),
            (14, 0.1, 1.2, '"고요한 밤, 거룩한 밤…"', None), (14, 1.2, 2.5, '"후주가 언제 나와요?"', YEL),
            (15, 0.2, 2.0, '"지혜에게 성탄이란?"', None), (15, 2.0, 3.3, '"기쁨"', YEL),
            (16, 0.1, 3.9, '"다 한 명씩 얼빡샷 하네"', YEL),
            (17, 0.1, 2.0, '"연출님에게 성탄이란?"', None), (17, 3.0, 4.7, '"기쁜 날"', YEL),
            (18, 0.0, 1.7, '"마지막으로…"', None)]
    T = [dict(png=text_png('e3m_tease', ['"지금 시간이 몇 시지?"'], 1250, size=96, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('e3m_rw', ['◀◀  그날 아침'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('e3m_hook', ['귀갓길 다음 날,', ('공연 당일 아침', YEL)], 380, size=76), a=e[2], b=e[3], fi=0.1, fo=0.08),
         dict(png=label('e3m', 3), a=e[2], b=e[22], fi=0.1, fo=0.01),
         dict(png=text_png('e3m_chaos', [('리허설 대혼란', YEL)], 700, size=110), a=e[12], b=e[12] + 1.0, fi=0.04, fo=0.08)]
    NAR = TXT
    for k in range(len(G)):
        T.append(dict(png=nar(f'e3m_n{k}', [TXT[k]], y=1250), a=st[k], b=min(st[k] + LEN[k] + 0.25, st[k + 1] if k + 1 < len(G) else tot)))
    for k, (ci, a0, b0, t, col) in enumerate(LIVE):
        sz = 120 if t == '"기쁨"' else 84
        T.append(dict(png=text_png(f'e3m_l{k}', [t], 1250, size=sz, **({'color': col} if col else {})), a=e[ci] + a0, b=min(e[ci] + b0, e[ci + 1]), fi=0.03, fo=0.03))
    ST3 = ['집', '맨해튼', '공연장', '대기실']
    R = lambda n, pos, a, b: dict(png=route_png(n, pos, stops=ST3), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('e3m_r0', 0.0, e[3], e[6]), R('e3m_r1', 1.0, e[6], e[11]), R('e3m_r2', 2.0, e[11], e[21]), R('e3m_r3', 3.0, e[21], e[22])]
    T += [dict(png=stamp_png('e3m_t1', '낮 12:39 · 집'), a=e[3], b=e[5]),
          dict(png=text_png('e3m_pop', ['12:00'], 700, size=150, color=YEL), a=e[5] + 0.15, b=e[6], fi=0.04),
          dict(png=stamp_png('e3m_t2', '오후 2:55 · 맨해튼'), a=e[6], b=e[9]),
          dict(png=stamp_png('e3m_t3', '오후 4:25 · 공연장'), a=e[11], b=e[12]),
          dict(png=stamp_png('e3m_t4', '오후 4:36 · 리허설'), a=e[12] + 1.0, b=e[18]),
          dict(png=stamp_png('e3m_t5', '저녁 6:43'), a=e[18], b=e[19]),
          dict(png=stamp_png('e3m_t6', '저녁 7:13'), a=e[19], b=e[21]),
          dict(png=stamp_png('e3m_t7', '저녁 7:43 · 대기실'), a=e[21], b=e[22]),
          dict(png=stamp_png('e3m_t8', '그날 밤'), a=e[22], b=tot),
          dict(png=text_png('e3m_ff', ['▶▶ x15'], 760, size=70, font=FM, stroke=6), a=e[19], b=e[20], fi=0.03),
          dict(png=text_png('e3m_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 2.5, b=tot)]
    render('20261215_메누하_귀갓길 3편_v12_음악', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[12] - 0.2, e[19] - 0.1)))
    mix_narration(OUT + '20261215_메누하_귀갓길 3편_v12_음악.mp4', narpos, OUT + '20261215_메누하_귀갓길 3편_v12_완성.mp4')
    print('tot', round(tot, 2), [round(x, 2) for x in e])


def ep3_v11():
    """3편 v11(12/15): v10 + 대표 나레이션(ElevenLabs 2차, 웃음 포함) 입힘, 장면을 나레이션 길이에 맞춤, 48kHz. 이하 v10: 대표 "스토리가 약하다, 더 다양해야" → 리허설 대혼란 구성. 찬희 줄리어드 리사이틀 후 기차로 귀환(대표 확인),
    현장 목소리 장면 추가: 누나 먼저 해 x3 / 조금 더 빨리? / 후주가 언제 나와요? / 기쁨 / 얼빡샷 / 연출님에게 성탄이란 / 6:43 무대. 자막판(나레이션 대본 새로)."""
    M = 0.0
    S, N_ = G3, G3N
    clips = [dict(src=S + 'IMG_3428.MOV', t0=22.2, t1=23.45, z=(1.3, 1.55), c=(0.15, 0.85)),                        # 0 미리보기
             dict(src=S + 'IMG_3428.MOV', t0=8.0, t1=20.0, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.3, 1.3), c=(0.15, 0.85)),  # 1
             dict(src=S + 'IMG_3416.MOV', t0=0.3, t1=2.4, vol=M, z=(1.0, 1.28), c=(0.45, 0.3)),                       # 2
             dict(src=S + 'IMG_3416.MOV', t0=2.4, t1=4.9, vol=M, z=(1.3, 1.1), c=(0.2, 0.3), c2=(0.7, 0.4)),          # 3
             dict(src=S + 'IMG_3417.MOV', t0=4.3, t1=5.3, vol=M, z=(1.0, 1.4), c=(0.5, 0.4)),                         # 4
             dict(src=S + 'IMG_3417.MOV', t0=9.5, t1=12.1, vol=M, z=(1.25, 1.05), c=(0.3, 0.5), c2=(0.6, 0.6)),       # 5 12:00
             dict(src=N_ + 'IMG_3410.MOV', t0=3.0, t1=4.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.5), c2=(0.5, 0.35)),        # 6 맨해튼
             dict(src=N_ + 'IMG_3415.MOV', t0=0.8, t1=2.4, vol=M, z=(1.0, 1.12), c=(0.5, 0.6)),                       # 7 트리
             dict(src=N_ + 'IMG_3418.MOV', t0=2.0, t1=3.4, vol=M, z=(1.05, 1.05), c=(0.3, 0.5), c2=(0.7, 0.5)),       # 8 버스
             dict(src=N_ + 'IMG_4682.MOV', t0=0.5, t1=3.0, vol=M, z=(1.0, 1.25), c=(0.5, 0.45)),                      # 9 찬희 악보
             dict(src=N_ + 'IMG_4686.MOV', t0=1.0, t1=3.6, vol=M, z=(1.05, 1.15), c=(0.5, 0.5), c2=(0.6, 0.5)),       # 10 기차
             dict(src=S + 'IMG_3427.MOV', t0=1.0, t1=3.1, vol=M, z=(1.0, 1.15), c=(0.3, 0.6), c2=(0.6, 0.6)),         # 11 공연장 세팅
             dict(src=S + 'IMG_3428.MOV', t0=2.0, t1=5.4, z=(1.1, 1.3), c=(0.4, 0.5)),                                # 12 누나 먼저 해
             dict(src=S + 'IMG_3428.MOV', t0=120.1, t1=122.6, z=(1.1, 1.3), c=(0.4, 0.5)),                            # 13 조금 더 빨리?
             dict(src=S + 'IMG_3428.MOV', t0=415.8, t1=418.3, z=(1.1, 1.3), c=(0.4, 0.5)),                            # 14 후주가 언제
             dict(src=S + 'IMG_3428.MOV', t0=262.7, t1=266.0, z=(1.05, 1.5), c=(0.3, 0.35)),                          # 15 기쁨
             dict(src=S + 'IMG_3428.MOV', t0=270.4, t1=274.3, z=(1.2, 1.4), c=(0.3, 0.4)),                            # 16 얼빡샷
             dict(src=S + 'IMG_3428.MOV', t0=279.3, t1=284.0, z=(1.1, 1.35), c=(0.4, 0.4)),                           # 17 연출님
             dict(src=S + 'IMG_3429.MOV', t0=0.0, t1=1.7, z=(1.0, 1.15)),                                             # 18 6:43 무대
             dict(src=S + 'IMG_3440.MOV', t0=100.0, t1=130.0, vol=M, spd=15.0, z=(1.0, 1.15)),                        # 19 피아노 x15
             dict(src=S + 'IMG_3438.MOV', t0=3.0, t1=4.2, vol=M, z=(1.2, 1.0)),                                       # 20 무대
             dict(src=S + 'IMG_5420.MOV', t0=8.0, t1=10.4, vol=M, z=(1.0, 1.3), c=(0.5, 0.4)),                        # 21 정장
             dict(src=S + 'IMG_8590.MOV', t0=5.0, t1=6.0, vol=M, z=(1.15, 1.25)),                                     # 22 예고
             dict(src=S + 'IMG_8602.MOV', t0=1.0, t1=3.5, vol=M, z=(1.0, 1.12), c=(0.5, 0.9), c2=(0.5, 0.9))]         # 23 객석
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    NV = '/tmp/claude-0/s/967157151719/scratchpad/gw/nar3b/'
    G = [2, 3, 5, 6, 9, 10, 11, 19, 21]
    LEN = [1.88, 3.40, 2.38, 2.87, 2.20, 2.10, 1.77, 2.18, 2.05]
    TXT = ['새벽 4시에 잠든 트리오.', '리허설은 오전 10시 반이었는데…', '결국 12시에 허겁지겁 시작.', '오후, 첼리스트 은애는 맨해튼에서.',
           '찬희는 줄리어드 솔로 리사이틀.', '끝나자마자 기차로 공연장까지.', '공연장은 이미 리허설 중.', '저녁, 무대가 채워진다.', '그리고, 정장을 입는다.']
    st = [e[c] + 0.1 for c in G]
    narpos = [(NV + f'L{k}.wav', st[k]) for k in range(len(G))]
    # 현장 목소리 자막: (클립, 클립 안 시작, 끝, 문구, 색)
    LIVE = [(12, 0.1, 1.0, '"누나 먼저 해"', None), (12, 1.0, 2.0, '"누나 먼저 해"', None), (12, 2.0, 3.4, '"누나 먼저 하라고"', YEL),
            (13, 0.2, 1.8, '"조금 더 빨리 나와줄 수 있어요?"', None), (13, 1.8, 2.5, '"조금 더 빨리?"', YEL),
            (14, 0.1, 1.2, '"고요한 밤, 거룩한 밤…"', None), (14, 1.2, 2.5, '"후주가 언제 나와요?"', YEL),
            (15, 0.2, 2.0, '"지혜에게 성탄이란?"', None), (15, 2.0, 3.3, '"기쁨"', YEL),
            (16, 0.1, 3.9, '"다 한 명씩 얼빡샷 하네"', YEL),
            (17, 0.1, 2.0, '"연출님에게 성탄이란?"', None), (17, 3.0, 4.7, '"기쁜 날"', YEL),
            (18, 0.0, 1.7, '"마지막으로…"', None)]
    T = [dict(png=text_png('e3k_tease', ['"지금 시간이 몇 시지?"'], 1250, size=96, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('e3k_rw', ['◀◀  그날 아침'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('e3k_hook', ['귀갓길 다음 날,', ('공연 당일 아침', YEL)], 380, size=76), a=e[2], b=e[3], fi=0.1, fo=0.08),
         dict(png=label('e3k', 3), a=e[2], b=e[22], fi=0.1, fo=0.01),
         dict(png=text_png('e3k_chaos', [('리허설 대혼란', YEL)], 700, size=110), a=e[12], b=e[12] + 1.0, fi=0.04, fo=0.08)]
    NAR = TXT
    for k in range(len(G)):
        T.append(dict(png=nar(f'e3k_n{k}', [TXT[k]], y=1250), a=st[k], b=min(st[k] + LEN[k] + 0.25, st[k + 1] if k + 1 < len(G) else tot)))
    for k, (ci, a0, b0, t, col) in enumerate(LIVE):
        sz = 120 if t == '"기쁨"' else 84
        T.append(dict(png=text_png(f'e3k_l{k}', [t], 1250, size=sz, **({'color': col} if col else {})), a=e[ci] + a0, b=min(e[ci] + b0, e[ci + 1]), fi=0.03, fo=0.03))
    ST3 = ['집', '맨해튼', '공연장', '대기실']
    R = lambda n, pos, a, b: dict(png=route_png(n, pos, stops=ST3), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('e3k_r0', 0.0, e[3], e[6]), R('e3k_r1', 1.0, e[6], e[11]), R('e3k_r2', 2.0, e[11], e[21]), R('e3k_r3', 3.0, e[21], e[22])]
    T += [dict(png=stamp_png('e3k_t1', '낮 12:39 · 집'), a=e[3], b=e[5]),
          dict(png=text_png('e3k_pop', ['12:00'], 700, size=150, color=YEL), a=e[5] + 0.15, b=e[6], fi=0.04),
          dict(png=stamp_png('e3k_t2', '오후 2:55 · 맨해튼'), a=e[6], b=e[9]),
          dict(png=stamp_png('e3k_t3', '오후 4:25 · 공연장'), a=e[11], b=e[12]),
          dict(png=stamp_png('e3k_t4', '오후 4:36 · 리허설'), a=e[12] + 1.0, b=e[18]),
          dict(png=stamp_png('e3k_t5', '저녁 6:43'), a=e[18], b=e[19]),
          dict(png=stamp_png('e3k_t6', '저녁 7:13'), a=e[19], b=e[21]),
          dict(png=stamp_png('e3k_t7', '저녁 7:43 · 대기실'), a=e[21], b=e[22]),
          dict(png=stamp_png('e3k_t8', '그날 밤'), a=e[22], b=tot),
          dict(png=text_png('e3k_ff', ['▶▶ x15'], 760, size=70, font=FM, stroke=6), a=e[19], b=e[20], fi=0.03),
          dict(png=text_png('e3k_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 2.5, b=tot)]
    render('20261215_메누하_귀갓길 3편_v11_음악', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[12] - 0.2, e[19] - 0.1)))
    mix_narration(OUT + '20261215_메누하_귀갓길 3편_v11_음악.mp4', narpos, OUT + '20261215_메누하_귀갓길 3편_v11_완성.mp4')
    print('tot', round(tot, 2), [round(x, 2) for x in e])


def ep3_v10():
    """3편 v10(12/15): 대표 "스토리가 약하다, 더 다양해야" → 리허설 대혼란 구성. 찬희 줄리어드 리사이틀 후 기차로 귀환(대표 확인),
    현장 목소리 장면 추가: 누나 먼저 해 x3 / 조금 더 빨리? / 후주가 언제 나와요? / 기쁨 / 얼빡샷 / 연출님에게 성탄이란 / 6:43 무대. 자막판(나레이션 대본 새로)."""
    M = 0.0
    S, N_ = G3, G3N
    clips = [dict(src=S + 'IMG_3428.MOV', t0=22.2, t1=23.45, z=(1.3, 1.55), c=(0.15, 0.85)),                        # 0 미리보기
             dict(src=S + 'IMG_3428.MOV', t0=8.0, t1=20.0, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.3, 1.3), c=(0.15, 0.85)),  # 1
             dict(src=S + 'IMG_3416.MOV', t0=0.3, t1=2.4, vol=M, z=(1.0, 1.28), c=(0.45, 0.3)),                       # 2
             dict(src=S + 'IMG_3416.MOV', t0=2.4, t1=4.9, vol=M, z=(1.3, 1.1), c=(0.2, 0.3), c2=(0.7, 0.4)),          # 3
             dict(src=S + 'IMG_3417.MOV', t0=4.3, t1=5.3, vol=M, z=(1.0, 1.4), c=(0.5, 0.4)),                         # 4
             dict(src=S + 'IMG_3417.MOV', t0=9.5, t1=12.1, vol=M, z=(1.25, 1.05), c=(0.3, 0.5), c2=(0.6, 0.6)),       # 5 12:00
             dict(src=N_ + 'IMG_3410.MOV', t0=3.0, t1=4.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.5), c2=(0.5, 0.35)),        # 6 맨해튼
             dict(src=N_ + 'IMG_3415.MOV', t0=0.8, t1=2.4, vol=M, z=(1.0, 1.12), c=(0.5, 0.6)),                       # 7 트리
             dict(src=N_ + 'IMG_3418.MOV', t0=2.0, t1=3.4, vol=M, z=(1.05, 1.05), c=(0.3, 0.5), c2=(0.7, 0.5)),       # 8 버스
             dict(src=N_ + 'IMG_4682.MOV', t0=0.5, t1=2.7, vol=M, z=(1.0, 1.25), c=(0.5, 0.45)),                      # 9 찬희 악보
             dict(src=N_ + 'IMG_4686.MOV', t0=1.0, t1=3.6, vol=M, z=(1.05, 1.15), c=(0.5, 0.5), c2=(0.6, 0.5)),       # 10 기차
             dict(src=S + 'IMG_3427.MOV', t0=1.0, t1=2.4, vol=M, z=(1.0, 1.15), c=(0.3, 0.6), c2=(0.6, 0.6)),         # 11 공연장 세팅
             dict(src=S + 'IMG_3428.MOV', t0=2.0, t1=5.4, z=(1.1, 1.3), c=(0.4, 0.5)),                                # 12 누나 먼저 해
             dict(src=S + 'IMG_3428.MOV', t0=120.1, t1=122.6, z=(1.1, 1.3), c=(0.4, 0.5)),                            # 13 조금 더 빨리?
             dict(src=S + 'IMG_3428.MOV', t0=415.8, t1=418.3, z=(1.1, 1.3), c=(0.4, 0.5)),                            # 14 후주가 언제
             dict(src=S + 'IMG_3428.MOV', t0=262.7, t1=266.0, z=(1.05, 1.5), c=(0.3, 0.35)),                          # 15 기쁨
             dict(src=S + 'IMG_3428.MOV', t0=270.4, t1=274.3, z=(1.2, 1.4), c=(0.3, 0.4)),                            # 16 얼빡샷
             dict(src=S + 'IMG_3428.MOV', t0=279.3, t1=284.0, z=(1.1, 1.35), c=(0.4, 0.4)),                           # 17 연출님
             dict(src=S + 'IMG_3429.MOV', t0=0.0, t1=1.7, z=(1.0, 1.15)),                                             # 18 6:43 무대
             dict(src=S + 'IMG_3440.MOV', t0=100.0, t1=130.0, vol=M, spd=15.0, z=(1.0, 1.15)),                        # 19 피아노 x15
             dict(src=S + 'IMG_3438.MOV', t0=3.0, t1=4.2, vol=M, z=(1.2, 1.0)),                                       # 20 무대
             dict(src=S + 'IMG_5420.MOV', t0=8.0, t1=10.4, vol=M, z=(1.0, 1.3), c=(0.5, 0.4)),                        # 21 정장
             dict(src=S + 'IMG_8590.MOV', t0=5.0, t1=6.0, vol=M, z=(1.15, 1.25)),                                     # 22 예고
             dict(src=S + 'IMG_8602.MOV', t0=1.0, t1=3.5, vol=M, z=(1.0, 1.12), c=(0.5, 0.9), c2=(0.5, 0.9))]         # 23 객석
    e = [0]
    for c in clips: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    NARR = [((2, 2), '새벽 4시에 잠든 트리오.'),
            ((3, 4), '리허설은 오전 10시 반이었는데…'),
            ((5, 5), '결국 12시에 허겁지겁 시작.'),
            ((6, 8), '오후, 첼리스트 은애는 맨해튼에서.'),
            ((9, 9), '찬희는 줄리어드 솔로 리사이틀.'),
            ((10, 10), '끝나자마자 기차로 공연장까지.'),
            ((11, 11), '공연장은 이미 리허설 중.'),
            ((19, 20), '저녁, 무대가 채워진다.'),
            ((21, 21), '그리고, 정장을 입는다.')]
    # 현장 목소리 자막: (클립, 클립 안 시작, 끝, 문구, 색)
    LIVE = [(12, 0.1, 1.0, '"누나 먼저 해"', None), (12, 1.0, 2.0, '"누나 먼저 해"', None), (12, 2.0, 3.4, '"누나 먼저 하라고"', YEL),
            (13, 0.2, 1.8, '"조금 더 빨리 나와줄 수 있어요?"', None), (13, 1.8, 2.5, '"조금 더 빨리?"', YEL),
            (14, 0.1, 1.2, '"고요한 밤, 거룩한 밤…"', None), (14, 1.2, 2.5, '"후주가 언제 나와요?"', YEL),
            (15, 0.2, 2.0, '"지혜에게 성탄이란?"', None), (15, 2.0, 3.3, '"기쁨"', YEL),
            (16, 0.1, 3.9, '"다 한 명씩 얼빡샷 하네"', YEL),
            (17, 0.1, 2.0, '"연출님에게 성탄이란?"', None), (17, 3.0, 4.7, '"기쁜 날"', YEL),
            (18, 0.0, 1.7, '"마지막으로…"', None)]
    T = [dict(png=text_png('e3j_tease', ['"지금 시간이 몇 시지?"'], 1250, size=96, color=YEL), a=0.0, b=e[1], fi=0.01, fo=0.01),
         dict(png=text_png('e3j_rw', ['◀◀  그날 아침'], 760, size=84, font=FM, stroke=6), a=e[1], b=e[2], fi=0.01, fo=0.01),
         dict(png=text_png('e3j_hook', ['귀갓길 다음 날,', ('공연 당일 아침', YEL)], 380, size=76), a=e[2], b=e[3], fi=0.1, fo=0.08),
         dict(png=label('e3j', 3), a=e[2], b=e[22], fi=0.1, fo=0.01),
         dict(png=text_png('e3j_chaos', [('리허설 대혼란', YEL)], 700, size=110), a=e[12], b=e[12] + 1.0, fi=0.04, fo=0.08)]
    NAR = []
    for k, ((c0, c1), t) in enumerate(NARR):
        a, b = e[c0] + 0.1, e[c1 + 1] - 0.08
        T.append(dict(png=nar(f'e3j_n{k}', [t], y=1250), a=a, b=b)); NAR.append(t)
    for k, (ci, a0, b0, t, col) in enumerate(LIVE):
        sz = 120 if t == '"기쁨"' else 84
        T.append(dict(png=text_png(f'e3j_l{k}', [t], 1250, size=sz, **({'color': col} if col else {})), a=e[ci] + a0, b=min(e[ci] + b0, e[ci + 1]), fi=0.03, fo=0.03))
    ST3 = ['집', '맨해튼', '공연장', '대기실']
    R = lambda n, pos, a, b: dict(png=route_png(n, pos, stops=ST3), a=a, b=b, fi=0.15, fo=0.1)
    T += [R('e3j_r0', 0.0, e[3], e[6]), R('e3j_r1', 1.0, e[6], e[11]), R('e3j_r2', 2.0, e[11], e[21]), R('e3j_r3', 3.0, e[21], e[22])]
    T += [dict(png=stamp_png('e3j_t1', '낮 12:39 · 집'), a=e[3], b=e[5]),
          dict(png=text_png('e3j_pop', ['12:00'], 700, size=150, color=YEL), a=e[5] + 0.15, b=e[6], fi=0.04),
          dict(png=stamp_png('e3j_t2', '오후 2:55 · 맨해튼'), a=e[6], b=e[9]),
          dict(png=stamp_png('e3j_t3', '오후 4:25 · 공연장'), a=e[11], b=e[12]),
          dict(png=stamp_png('e3j_t4', '오후 4:36 · 리허설'), a=e[12] + 1.0, b=e[18]),
          dict(png=stamp_png('e3j_t5', '저녁 6:43'), a=e[18], b=e[19]),
          dict(png=stamp_png('e3j_t6', '저녁 7:13'), a=e[19], b=e[21]),
          dict(png=stamp_png('e3j_t7', '저녁 7:43 · 대기실'), a=e[21], b=e[22]),
          dict(png=stamp_png('e3j_t8', '그날 밤'), a=e[22], b=tot),
          dict(png=text_png('e3j_ff', ['▶▶ x15'], 760, size=70, font=FM, stroke=6), a=e[19], b=e[20], fi=0.03),
          dict(png=text_png('e3j_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 2.5, b=tot)]
    render('20261215_메누하_귀갓길 3편_v10_자막판', clips, T,
           bgm=dict(src=BGM22, ss=58.0, start=e[2] - 0.05, vol=0.5, voice=1.0, mute=(e[12] - 0.2, e[19] - 0.1)))
    with open(OUT + '20261215_메누하_귀갓길 3편_나레이션 대본_v10_복사용.txt', 'w') as f:
        f.write('\n'.join(NAR) + '\n')
    print('tot', round(tot, 2), [round(x, 2) for x in e])


def ep3_v23():
    """3편 v23(12/16): 대표 "첫 장면 3분할, 맨해튼 풍경도" → 위 2:55 맨해튼 / 가운데 3:40 줄리어드 / 아래 4:25 공연장 (gw3/split3.mp4). 이하 v22: 대표 "훅 약함, 자막 겹침" → 훅을 화면 분할(위 줄리어드 3:40 찬희 / 아래 4:25 공연장 세팅, gw3/split.mp4). 나레이션 자막은 녹음 길이만큼만 떠서 현장 대사와 안 겹치게. 이하 v21: 훅 나레이션 녹음(nar3f/H.wav, 쉼 줄여 3.7초) 넣고 훅 장면 3.7초로. 은애 자막이 프로그램 장면으로 넘어가지 않게. 이하 v20: 대표 "만족스럽지 못함, 2편 조회수 덜 나옴" → 데이터(2편 완주 47% vs 1편 85%) 보고 25초로 압축, 줄기를 찬희 하나로.
    훅: 줄리어드 무대 찬희 + '공연 3시간 전, 이 사람은 다른 무대에 있었다' → ◀◀ 그날 아침 → 트리오 12시 → 은애 맨해튼 → 찬희 리사이틀 끝나자마자 기차 → 리허설(누나 먼저) → 기쁨 → 밥 → 정장 → 공연 시작 → 얼굴 + 끝 문구."""
    M = 0.0
    S, N_ = G3, G3N
    C = []; I = {}
    def add(key, **kw): I[key] = len(C); C.append(kw)
    add('hook', src='/tmp/claude-0/s/967157151719/scratchpad/gw3/split3.mp4', t0=0.0, t1=3.75, vol=M, z=(1.0, 1.03), c=(0.5, 0.5))
    add('rw', src=S + 'IMG_3428.MOV', t0=8.0, t1=14.0, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.3, 1.3), c=(0.15, 0.85))
    add('vio2', src=S + 'IMG_3416.MOV', t0=2.0, t1=4.0, vol=M, z=(1.35, 1.15), c=(0.2, 0.3), c2=(0.7, 0.4))
    add('cello', src=S + 'IMG_3417.MOV', t0=12.2, t1=14.7, vol=M, z=(1.0, 1.3), c=(0.5, 0.25))
    add('nyc1', src=N_ + 'IMG_3410.MOV', t0=3.0, t1=4.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.5), c2=(0.5, 0.35))
    add('nyc3', src=N_ + 'IMG_3418.MOV', t0=1.6, t1=3.3, vol=M, z=(1.05, 1.05), c=(0.3, 0.5), c2=(0.7, 0.5))
    add('prog', src=N_ + 'chanhee.MOV', t0=0.3, t1=1.1, vol=M, z=(1.0, 1.2), c=(0.5, 0.55))
    add('lobby', src='/tmp/claude-0/s/967157151719/scratchpad/gw3/new2/IMG_3442.MOV', t0=12.8, t1=13.9, vol=M, z=(1.0, 1.15), c=(0.5, 0.45))
    add('train', src=N_ + 'IMG_4686.MOV', t0=1.0, t1=2.1, vol=M, z=(1.05, 1.15), c=(0.5, 0.5), c2=(0.6, 0.5))
    add('nuna', src=S + 'IMG_3428.MOV', t0=3.95, t1=5.25, z=(1.2, 1.35), c=(0.4, 0.5))
    add('joy', src=S + 'IMG_3428.MOV', t0=262.85, t1=266.0, z=(1.05, 1.5), c=(0.3, 0.35))
    add('meal', src='/tmp/claude-0/s/967157151719/scratchpad/gw3/new3/m1.mp4', t0=3.0, t1=5.6, vol=M, land=0.25, z=(1.0, 1.15), c=(0.5, 0.45))
    add('suit', src=S + 'IMG_5420.MOV', t0=8.0, t1=9.8, vol=M, z=(1.0, 1.3), c=(0.5, 0.4))
    add('teaser', src=S + 'IMG_8590.MOV', t0=5.0, t1=6.6, vol=M, z=(1.15, 1.3), c=(0.45, 0.4))
    add('face', src=S + 'IMG_8592.MOV', t0=2.0, t1=3.4, vol=M, z=(1.8, 2.0), c=(0.53, 0.36))
    e = [0]
    for c in C: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    E = lambda k, end=False: e[I[k] + (1 if end else 0)]
    NV = '/tmp/claude-0/s/967157151719/scratchpad/gw/nar3d/'
    NE = '/tmp/claude-0/s/967157151719/scratchpad/gw/nar3e/'
    NL = [(NV + 'L0.wav', 'vio2', 0.05, '새벽 4시에 잠든 트리오.'),
          (NV + 'L2.wav', 'cello', 0.05, '결국 12시에 허겁지겁 시작.'),
          (NV + 'L3.wav', 'nyc1', 0.05, '오후, 첼리스트 은애는 맨해튼에서.'),
          (NV + 'L5.wav', 'lobby', 0.05, '끝나자마자 기차로 공연장까지.'),
          (NE + 'M.wav', 'meal', 0.1, '도착하자마자, 일단 밥부터.'),
          (NV + 'L8.wav', 'suit', 0.03, '그리고, 정장을 입는다.'),
          (NE + 'E.wav', 'teaser', 0.05, '그리고 드디어, 공연이 시작된다.')]
    DUR = [1.95, 2.43, 3.10, 2.12, 2.45, 1.75, 2.93]
    narpos = [(f, E(k) + d) for f, k, d, _ in NL] + [('/tmp/claude-0/s/967157151719/scratchpad/gw/nar3f/H.wav', 0.02)]
    T = [dict(png=text_png('e3y_top', ['오후 2:55 · 맨해튼'], 40, size=52, font=FM, stroke=5), a=0.0, b=E('rw'), fi=0.01, fo=0.05),
         dict(png=text_png('e3y_mid', ['오후 3:40 · 줄리어드'], 682, size=52, font=FM, stroke=5), a=0.0, b=E('rw'), fi=0.01, fo=0.05),
         dict(png=text_png('e3y_bot', ['오후 4:25 · 공연장'], 1324, size=52, font=FM, stroke=5), a=0.0, b=E('rw'), fi=0.01, fo=0.05),
         dict(png=text_png('e3y_hook', [('공연 3시간 전', YEL)], 1680, size=100), a=0.0, b=E('rw'), fi=0.01, fo=0.05),
         dict(png=text_png('e3y_rw', ['◀◀  그날 아침'], 760, size=84, font=FM, stroke=6), a=E('rw'), b=E('vio2'), fi=0.01, fo=0.01),
         dict(png=label('e3v', 3), a=E('vio2'), b=E('face'), fi=0.1, fo=0.05)]
    for k, (f, ck, d, t) in enumerate(NL):
        nxt = E(NL[k + 1][1]) if k + 1 < len(NL) else tot
        T.append(dict(png=nar(f'e3y_n{k}', [t], y=1250), a=E(ck) + d, b=min(E(ck) + d + DUR[k] + 0.15, nxt, E('face'))))
    LIVE = [('nuna', 0.0, 1.3, '"누나 먼저 하라고"', YEL), ('joy', 0.1, 1.8, '"지혜에게 성탄이란?"', None), ('joy', 1.8, 3.15, '"기쁨"', YEL)]
    for k, (ck, a0, b0, t, col) in enumerate(LIVE):
        sz = 120 if t == '"기쁨"' else 84
        T.append(dict(png=text_png(f'e3y_l{k}', [t], 1250, size=sz, **({'color': col} if col else {})), a=E(ck) + a0, b=min(E(ck) + b0, E(ck, True)), fi=0.03, fo=0.03))
    TS = ['낮 12시', '오후 3시', '4시 반', '8시 공연']
    BAR = [('vio2', 'nyc1', 0.0, 0.15), ('nyc1', 'prog', 0.95, 0.95), ('prog', 'lobby', 1.25, 1.25), ('lobby', 'train', 1.65, 1.65), ('train', 'nuna', 1.95, 1.95),
           ('nuna', 'joy', 2.05, 2.05), ('joy', 'meal', 2.1, 2.1), ('meal', 'suit', 2.6, 2.6), ('suit', 'teaser', 2.92, 2.92)]
    for k, (k0, k1, p0, p1) in enumerate(BAR):
        a, b = E(k0), E(k1)
        if p0 == p1:
            T.append(dict(png=route_png(f'e3y_b{k}', p0, stops=TS), a=a, b=b, fi=0.12 if k == 0 else 0.0, fo=0.1 if k == len(BAR) - 1 else 0.0))
        else:
            n = 4
            for q in range(n):
                T.append(dict(png=route_png(f'e3y_b{k}_{q}', p0 + (p1 - p0) * q / (n - 1), stops=TS), a=a + (b - a) * q / n, b=a + (b - a) * (q + 1) / n, fi=0.12 if q == 0 else 0.0, fo=0.0))
    T += [dict(png=text_png('e3y_pop', ['12:00'], 700, size=150, color=YEL), a=E('cello') + 0.15, b=E('nyc1'), fi=0.04),
          dict(png=stamp_png('e3y_night', '그날 밤 · 공연장'), a=E('teaser'), b=E('face')),
          dict(png=text_png('e3y_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 1.4, b=tot)]
    render('20261216_메누하_귀갓길 3편_v23_음악', C, T,
           bgm=dict(src=BGM22, ss=58.0, start=0.0, vol=0.5, voice=1.0, mute=(E('nuna') - 0.2, E('meal'))))
    mix_narration(OUT + '20261216_메누하_귀갓길 3편_v23_음악.mp4', narpos, OUT + '20261216_메누하_귀갓길 3편_v23_완성.mp4')
    print('tot', round(tot, 2), {k: round(e[v], 2) for k, v in I.items()})


def ep3_v22():
    """3편 v22(12/16): 대표 "훅 약함, 자막 겹침" → 훅을 화면 분할(위 줄리어드 3:40 찬희 / 아래 4:25 공연장 세팅, gw3/split.mp4). 나레이션 자막은 녹음 길이만큼만 떠서 현장 대사와 안 겹치게. 이하 v21: 훅 나레이션 녹음(nar3f/H.wav, 쉼 줄여 3.7초) 넣고 훅 장면 3.7초로. 은애 자막이 프로그램 장면으로 넘어가지 않게. 이하 v20: 대표 "만족스럽지 못함, 2편 조회수 덜 나옴" → 데이터(2편 완주 47% vs 1편 85%) 보고 25초로 압축, 줄기를 찬희 하나로.
    훅: 줄리어드 무대 찬희 + '공연 3시간 전, 이 사람은 다른 무대에 있었다' → ◀◀ 그날 아침 → 트리오 12시 → 은애 맨해튼 → 찬희 리사이틀 끝나자마자 기차 → 리허설(누나 먼저) → 기쁨 → 밥 → 정장 → 공연 시작 → 얼굴 + 끝 문구."""
    M = 0.0
    S, N_ = G3, G3N
    C = []; I = {}
    def add(key, **kw): I[key] = len(C); C.append(kw)
    add('hook', src='/tmp/claude-0/s/967157151719/scratchpad/gw3/split.mp4', t0=0.0, t1=3.75, vol=M, z=(1.0, 1.04), c=(0.5, 0.5))
    add('rw', src=S + 'IMG_3428.MOV', t0=8.0, t1=14.0, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.3, 1.3), c=(0.15, 0.85))
    add('vio2', src=S + 'IMG_3416.MOV', t0=2.0, t1=4.0, vol=M, z=(1.35, 1.15), c=(0.2, 0.3), c2=(0.7, 0.4))
    add('cello', src=S + 'IMG_3417.MOV', t0=12.2, t1=14.7, vol=M, z=(1.0, 1.3), c=(0.5, 0.25))
    add('nyc1', src=N_ + 'IMG_3410.MOV', t0=3.0, t1=4.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.5), c2=(0.5, 0.35))
    add('nyc3', src=N_ + 'IMG_3418.MOV', t0=1.6, t1=3.3, vol=M, z=(1.05, 1.05), c=(0.3, 0.5), c2=(0.7, 0.5))
    add('prog', src=N_ + 'chanhee.MOV', t0=0.3, t1=1.1, vol=M, z=(1.0, 1.2), c=(0.5, 0.55))
    add('lobby', src='/tmp/claude-0/s/967157151719/scratchpad/gw3/new2/IMG_3442.MOV', t0=12.8, t1=13.9, vol=M, z=(1.0, 1.15), c=(0.5, 0.45))
    add('train', src=N_ + 'IMG_4686.MOV', t0=1.0, t1=2.1, vol=M, z=(1.05, 1.15), c=(0.5, 0.5), c2=(0.6, 0.5))
    add('nuna', src=S + 'IMG_3428.MOV', t0=3.95, t1=5.25, z=(1.2, 1.35), c=(0.4, 0.5))
    add('joy', src=S + 'IMG_3428.MOV', t0=262.85, t1=266.0, z=(1.05, 1.5), c=(0.3, 0.35))
    add('meal', src='/tmp/claude-0/s/967157151719/scratchpad/gw3/new3/m1.mp4', t0=3.0, t1=5.6, vol=M, land=0.25, z=(1.0, 1.15), c=(0.5, 0.45))
    add('suit', src=S + 'IMG_5420.MOV', t0=8.0, t1=9.8, vol=M, z=(1.0, 1.3), c=(0.5, 0.4))
    add('teaser', src=S + 'IMG_8590.MOV', t0=5.0, t1=6.6, vol=M, z=(1.15, 1.3), c=(0.45, 0.4))
    add('face', src=S + 'IMG_8592.MOV', t0=2.0, t1=3.4, vol=M, z=(1.8, 2.0), c=(0.53, 0.36))
    e = [0]
    for c in C: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    E = lambda k, end=False: e[I[k] + (1 if end else 0)]
    NV = '/tmp/claude-0/s/967157151719/scratchpad/gw/nar3d/'
    NE = '/tmp/claude-0/s/967157151719/scratchpad/gw/nar3e/'
    NL = [(NV + 'L0.wav', 'vio2', 0.05, '새벽 4시에 잠든 트리오.'),
          (NV + 'L2.wav', 'cello', 0.05, '결국 12시에 허겁지겁 시작.'),
          (NV + 'L3.wav', 'nyc1', 0.05, '오후, 첼리스트 은애는 맨해튼에서.'),
          (NV + 'L5.wav', 'lobby', 0.05, '끝나자마자 기차로 공연장까지.'),
          (NE + 'M.wav', 'meal', 0.1, '도착하자마자, 일단 밥부터.'),
          (NV + 'L8.wav', 'suit', 0.03, '그리고, 정장을 입는다.'),
          (NE + 'E.wav', 'teaser', 0.05, '그리고 드디어, 공연이 시작된다.')]
    DUR = [1.95, 2.43, 3.10, 2.12, 2.45, 1.75, 2.93]
    narpos = [(f, E(k) + d) for f, k, d, _ in NL] + [('/tmp/claude-0/s/967157151719/scratchpad/gw/nar3f/H.wav', 0.02)]
    T = [dict(png=text_png('e3x_top', ['오후 3:40 · 줄리어드'], 80, size=56, font=FM, stroke=5), a=0.0, b=E('rw'), fi=0.01, fo=0.05),
         dict(png=text_png('e3x_bot', ['오후 4:25 · 공연장'], 1040, size=56, font=FM, stroke=5), a=0.0, b=E('rw'), fi=0.01, fo=0.05),
         dict(png=text_png('e3x_hook', [('공연 3시간 전', YEL)], 1500, size=96), a=0.0, b=E('rw'), fi=0.01, fo=0.05),
         dict(png=text_png('e3x_rw', ['◀◀  그날 아침'], 760, size=84, font=FM, stroke=6), a=E('rw'), b=E('vio2'), fi=0.01, fo=0.01),
         dict(png=label('e3v', 3), a=E('vio2'), b=E('face'), fi=0.1, fo=0.05)]
    for k, (f, ck, d, t) in enumerate(NL):
        nxt = E(NL[k + 1][1]) if k + 1 < len(NL) else tot
        T.append(dict(png=nar(f'e3x_n{k}', [t], y=1250), a=E(ck) + d, b=min(E(ck) + d + DUR[k] + 0.15, nxt, E('face'))))
    LIVE = [('nuna', 0.0, 1.3, '"누나 먼저 하라고"', YEL), ('joy', 0.1, 1.8, '"지혜에게 성탄이란?"', None), ('joy', 1.8, 3.15, '"기쁨"', YEL)]
    for k, (ck, a0, b0, t, col) in enumerate(LIVE):
        sz = 120 if t == '"기쁨"' else 84
        T.append(dict(png=text_png(f'e3x_l{k}', [t], 1250, size=sz, **({'color': col} if col else {})), a=E(ck) + a0, b=min(E(ck) + b0, E(ck, True)), fi=0.03, fo=0.03))
    TS = ['낮 12시', '오후 3시', '4시 반', '8시 공연']
    BAR = [('vio2', 'nyc1', 0.0, 0.15), ('nyc1', 'prog', 0.95, 0.95), ('prog', 'lobby', 1.25, 1.25), ('lobby', 'train', 1.65, 1.65), ('train', 'nuna', 1.95, 1.95),
           ('nuna', 'joy', 2.05, 2.05), ('joy', 'meal', 2.1, 2.1), ('meal', 'suit', 2.6, 2.6), ('suit', 'teaser', 2.92, 2.92)]
    for k, (k0, k1, p0, p1) in enumerate(BAR):
        a, b = E(k0), E(k1)
        if p0 == p1:
            T.append(dict(png=route_png(f'e3x_b{k}', p0, stops=TS), a=a, b=b, fi=0.12 if k == 0 else 0.0, fo=0.1 if k == len(BAR) - 1 else 0.0))
        else:
            n = 4
            for q in range(n):
                T.append(dict(png=route_png(f'e3x_b{k}_{q}', p0 + (p1 - p0) * q / (n - 1), stops=TS), a=a + (b - a) * q / n, b=a + (b - a) * (q + 1) / n, fi=0.12 if q == 0 else 0.0, fo=0.0))
    T += [dict(png=text_png('e3x_pop', ['12:00'], 700, size=150, color=YEL), a=E('cello') + 0.15, b=E('nyc1'), fi=0.04),
          dict(png=stamp_png('e3x_night', '그날 밤 · 공연장'), a=E('teaser'), b=E('face')),
          dict(png=text_png('e3x_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 1.4, b=tot)]
    render('20261216_메누하_귀갓길 3편_v22_음악', C, T,
           bgm=dict(src=BGM22, ss=58.0, start=0.0, vol=0.5, voice=1.0, mute=(E('nuna') - 0.2, E('meal'))))
    mix_narration(OUT + '20261216_메누하_귀갓길 3편_v22_음악.mp4', narpos, OUT + '20261216_메누하_귀갓길 3편_v22_완성.mp4')
    print('tot', round(tot, 2), {k: round(e[v], 2) for k, v in I.items()})


def ep3_v21():
    """3편 v21(12/16): 훅 나레이션 녹음(nar3f/H.wav, 쉼 줄여 3.7초) 넣고 훅 장면 3.7초로. 은애 자막이 프로그램 장면으로 넘어가지 않게. 이하 v20: 대표 "만족스럽지 못함, 2편 조회수 덜 나옴" → 데이터(2편 완주 47% vs 1편 85%) 보고 25초로 압축, 줄기를 찬희 하나로.
    훅: 줄리어드 무대 찬희 + '공연 3시간 전, 이 사람은 다른 무대에 있었다' → ◀◀ 그날 아침 → 트리오 12시 → 은애 맨해튼 → 찬희 리사이틀 끝나자마자 기차 → 리허설(누나 먼저) → 기쁨 → 밥 → 정장 → 공연 시작 → 얼굴 + 끝 문구."""
    M = 0.0
    S, N_ = G3, G3N
    C = []; I = {}
    def add(key, **kw): I[key] = len(C); C.append(kw)
    add('hook', src=N_ + 'chanhee2.MOV', t0=60.0, t1=63.75, vol=M, z=(1.5, 2.0), c=(0.4, 0.78))
    add('rw', src=S + 'IMG_3428.MOV', t0=8.0, t1=14.0, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.3, 1.3), c=(0.15, 0.85))
    add('vio2', src=S + 'IMG_3416.MOV', t0=2.0, t1=4.0, vol=M, z=(1.35, 1.15), c=(0.2, 0.3), c2=(0.7, 0.4))
    add('cello', src=S + 'IMG_3417.MOV', t0=12.2, t1=14.7, vol=M, z=(1.0, 1.3), c=(0.5, 0.25))
    add('nyc1', src=N_ + 'IMG_3410.MOV', t0=3.0, t1=4.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.5), c2=(0.5, 0.35))
    add('nyc3', src=N_ + 'IMG_3418.MOV', t0=1.6, t1=3.3, vol=M, z=(1.05, 1.05), c=(0.3, 0.5), c2=(0.7, 0.5))
    add('prog', src=N_ + 'chanhee.MOV', t0=0.3, t1=1.1, vol=M, z=(1.0, 1.2), c=(0.5, 0.55))
    add('lobby', src='/tmp/claude-0/s/967157151719/scratchpad/gw3/new2/IMG_3442.MOV', t0=12.8, t1=13.9, vol=M, z=(1.0, 1.15), c=(0.5, 0.45))
    add('train', src=N_ + 'IMG_4686.MOV', t0=1.0, t1=2.1, vol=M, z=(1.05, 1.15), c=(0.5, 0.5), c2=(0.6, 0.5))
    add('nuna', src=S + 'IMG_3428.MOV', t0=3.95, t1=5.25, z=(1.2, 1.35), c=(0.4, 0.5))
    add('joy', src=S + 'IMG_3428.MOV', t0=262.85, t1=266.0, z=(1.05, 1.5), c=(0.3, 0.35))
    add('meal', src='/tmp/claude-0/s/967157151719/scratchpad/gw3/new3/m1.mp4', t0=3.0, t1=5.6, vol=M, land=0.25, z=(1.0, 1.15), c=(0.5, 0.45))
    add('suit', src=S + 'IMG_5420.MOV', t0=8.0, t1=9.8, vol=M, z=(1.0, 1.3), c=(0.5, 0.4))
    add('teaser', src=S + 'IMG_8590.MOV', t0=5.0, t1=6.6, vol=M, z=(1.15, 1.3), c=(0.45, 0.4))
    add('face', src=S + 'IMG_8592.MOV', t0=2.0, t1=3.4, vol=M, z=(1.8, 2.0), c=(0.53, 0.36))
    e = [0]
    for c in C: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    E = lambda k, end=False: e[I[k] + (1 if end else 0)]
    NV = '/tmp/claude-0/s/967157151719/scratchpad/gw/nar3d/'
    NE = '/tmp/claude-0/s/967157151719/scratchpad/gw/nar3e/'
    NL = [(NV + 'L0.wav', 'vio2', 0.05, '새벽 4시에 잠든 트리오.'),
          (NV + 'L2.wav', 'cello', 0.05, '결국 12시에 허겁지겁 시작.'),
          (NV + 'L3.wav', 'nyc1', 0.05, '오후, 첼리스트 은애는 맨해튼에서.'),
          (NV + 'L5.wav', 'lobby', 0.05, '끝나자마자 기차로 공연장까지.'),
          (NE + 'M.wav', 'meal', 0.1, '도착하자마자, 일단 밥부터.'),
          (NV + 'L8.wav', 'suit', 0.03, '그리고, 정장을 입는다.'),
          (NE + 'E.wav', 'teaser', 0.05, '그리고 드디어, 공연이 시작된다.')]
    narpos = [(f, E(k) + d) for f, k, d, _ in NL] + [('/tmp/claude-0/s/967157151719/scratchpad/gw/nar3f/H.wav', 0.02)]
    T = [dict(png=text_png('e3w_hook', ['공연 3시간 전,', ('이 사람은 다른 무대에 있었다.', YEL)], 380, size=72), a=0.0, b=E('rw'), fi=0.01, fo=0.05),
         dict(png=text_png('e3w_rw', ['◀◀  그날 아침'], 760, size=84, font=FM, stroke=6), a=E('rw'), b=E('vio2'), fi=0.01, fo=0.01),
         dict(png=label('e3v', 3), a=E('vio2'), b=E('face'), fi=0.1, fo=0.05)]
    for k, (f, ck, d, t) in enumerate(NL):
        nxt = E(NL[k + 1][1]) if k + 1 < len(NL) else tot
        T.append(dict(png=nar(f'e3w_n{k}', [t], y=1250), a=E(ck) + d, b=min(E(ck) + d + 3.2, nxt if ck != 'nyc1' else E('prog')) if ck != 'teaser' else E('face')))
    LIVE = [('nuna', 0.0, 1.3, '"누나 먼저 하라고"', YEL), ('joy', 0.1, 1.8, '"지혜에게 성탄이란?"', None), ('joy', 1.8, 3.15, '"기쁨"', YEL)]
    for k, (ck, a0, b0, t, col) in enumerate(LIVE):
        sz = 120 if t == '"기쁨"' else 84
        T.append(dict(png=text_png(f'e3w_l{k}', [t], 1250, size=sz, **({'color': col} if col else {})), a=E(ck) + a0, b=min(E(ck) + b0, E(ck, True)), fi=0.03, fo=0.03))
    TS = ['낮 12시', '오후 3시', '4시 반', '8시 공연']
    BAR = [('vio2', 'nyc1', 0.0, 0.15), ('nyc1', 'prog', 0.95, 0.95), ('prog', 'lobby', 1.25, 1.25), ('lobby', 'train', 1.65, 1.65), ('train', 'nuna', 1.95, 1.95),
           ('nuna', 'joy', 2.05, 2.05), ('joy', 'meal', 2.1, 2.1), ('meal', 'suit', 2.6, 2.6), ('suit', 'teaser', 2.92, 2.92)]
    for k, (k0, k1, p0, p1) in enumerate(BAR):
        a, b = E(k0), E(k1)
        if p0 == p1:
            T.append(dict(png=route_png(f'e3w_b{k}', p0, stops=TS), a=a, b=b, fi=0.12 if k == 0 else 0.0, fo=0.1 if k == len(BAR) - 1 else 0.0))
        else:
            n = 4
            for q in range(n):
                T.append(dict(png=route_png(f'e3w_b{k}_{q}', p0 + (p1 - p0) * q / (n - 1), stops=TS), a=a + (b - a) * q / n, b=a + (b - a) * (q + 1) / n, fi=0.12 if q == 0 else 0.0, fo=0.0))
    T += [dict(png=text_png('e3w_pop', ['12:00'], 700, size=150, color=YEL), a=E('cello') + 0.15, b=E('nyc1'), fi=0.04),
          dict(png=stamp_png('e3w_night', '그날 밤 · 공연장'), a=E('teaser'), b=E('face')),
          dict(png=text_png('e3w_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 1.4, b=tot)]
    render('20261216_메누하_귀갓길 3편_v21_음악', C, T,
           bgm=dict(src=BGM22, ss=58.0, start=0.0, vol=0.5, voice=1.0, mute=(E('nuna') - 0.2, E('meal'))))
    mix_narration(OUT + '20261216_메누하_귀갓길 3편_v21_음악.mp4', narpos, OUT + '20261216_메누하_귀갓길 3편_v21_완성.mp4')
    print('tot', round(tot, 2), {k: round(e[v], 2) for k, v in I.items()})


def ep3_v20():
    """3편 v20(12/16): 대표 "만족스럽지 못함, 2편 조회수 덜 나옴" → 데이터(2편 완주 47% vs 1편 85%) 보고 25초로 압축, 줄기를 찬희 하나로.
    훅: 줄리어드 무대 찬희 + '공연 3시간 전, 이 사람은 다른 무대에 있었다' → ◀◀ 그날 아침 → 트리오 12시 → 은애 맨해튼 → 찬희 리사이틀 끝나자마자 기차 → 리허설(누나 먼저) → 기쁨 → 밥 → 정장 → 공연 시작 → 얼굴 + 끝 문구."""
    M = 0.0
    S, N_ = G3, G3N
    C = []; I = {}
    def add(key, **kw): I[key] = len(C); C.append(kw)
    add('hook', src=N_ + 'chanhee2.MOV', t0=60.0, t1=62.0, vol=M, z=(1.6, 2.0), c=(0.4, 0.78))
    add('rw', src=S + 'IMG_3428.MOV', t0=8.0, t1=14.0, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.3, 1.3), c=(0.15, 0.85))
    add('vio2', src=S + 'IMG_3416.MOV', t0=2.0, t1=4.0, vol=M, z=(1.35, 1.15), c=(0.2, 0.3), c2=(0.7, 0.4))
    add('cello', src=S + 'IMG_3417.MOV', t0=12.2, t1=14.7, vol=M, z=(1.0, 1.3), c=(0.5, 0.25))
    add('nyc1', src=N_ + 'IMG_3410.MOV', t0=3.0, t1=4.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.5), c2=(0.5, 0.35))
    add('nyc3', src=N_ + 'IMG_3418.MOV', t0=1.6, t1=3.3, vol=M, z=(1.05, 1.05), c=(0.3, 0.5), c2=(0.7, 0.5))
    add('prog', src=N_ + 'chanhee.MOV', t0=0.3, t1=1.1, vol=M, z=(1.0, 1.2), c=(0.5, 0.55))
    add('lobby', src='/tmp/claude-0/s/967157151719/scratchpad/gw3/new2/IMG_3442.MOV', t0=12.8, t1=13.9, vol=M, z=(1.0, 1.15), c=(0.5, 0.45))
    add('train', src=N_ + 'IMG_4686.MOV', t0=1.0, t1=2.1, vol=M, z=(1.05, 1.15), c=(0.5, 0.5), c2=(0.6, 0.5))
    add('nuna', src=S + 'IMG_3428.MOV', t0=3.95, t1=5.25, z=(1.2, 1.35), c=(0.4, 0.5))
    add('joy', src=S + 'IMG_3428.MOV', t0=262.85, t1=266.0, z=(1.05, 1.5), c=(0.3, 0.35))
    add('meal', src='/tmp/claude-0/s/967157151719/scratchpad/gw3/new3/m1.mp4', t0=3.0, t1=5.6, vol=M, land=0.25, z=(1.0, 1.15), c=(0.5, 0.45))
    add('suit', src=S + 'IMG_5420.MOV', t0=8.0, t1=9.8, vol=M, z=(1.0, 1.3), c=(0.5, 0.4))
    add('teaser', src=S + 'IMG_8590.MOV', t0=5.0, t1=6.6, vol=M, z=(1.15, 1.3), c=(0.45, 0.4))
    add('face', src=S + 'IMG_8592.MOV', t0=2.0, t1=3.4, vol=M, z=(1.8, 2.0), c=(0.53, 0.36))
    e = [0]
    for c in C: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    E = lambda k, end=False: e[I[k] + (1 if end else 0)]
    NV = '/tmp/claude-0/s/967157151719/scratchpad/gw/nar3d/'
    NE = '/tmp/claude-0/s/967157151719/scratchpad/gw/nar3e/'
    NL = [(NV + 'L0.wav', 'vio2', 0.05, '새벽 4시에 잠든 트리오.'),
          (NV + 'L2.wav', 'cello', 0.05, '결국 12시에 허겁지겁 시작.'),
          (NV + 'L3.wav', 'nyc1', 0.05, '오후, 첼리스트 은애는 맨해튼에서.'),
          (NV + 'L5.wav', 'lobby', 0.05, '끝나자마자 기차로 공연장까지.'),
          (NE + 'M.wav', 'meal', 0.1, '도착하자마자, 일단 밥부터.'),
          (NV + 'L8.wav', 'suit', 0.03, '그리고, 정장을 입는다.'),
          (NE + 'E.wav', 'teaser', 0.05, '그리고 드디어, 공연이 시작된다.')]
    narpos = [(f, E(k) + d) for f, k, d, _ in NL]
    T = [dict(png=text_png('e3v_hook', ['공연 3시간 전,', ('이 사람은 다른 무대에 있었다.', YEL)], 380, size=72), a=0.0, b=E('rw'), fi=0.01, fo=0.05),
         dict(png=text_png('e3v_rw', ['◀◀  그날 아침'], 760, size=84, font=FM, stroke=6), a=E('rw'), b=E('vio2'), fi=0.01, fo=0.01),
         dict(png=label('e3v', 3), a=E('vio2'), b=E('face'), fi=0.1, fo=0.05)]
    for k, (f, ck, d, t) in enumerate(NL):
        nxt = E(NL[k + 1][1]) if k + 1 < len(NL) else tot
        T.append(dict(png=nar(f'e3v_n{k}', [t], y=1250), a=E(ck) + d, b=min(E(ck) + d + 3.2, nxt) if ck != 'teaser' else E('face')))
    LIVE = [('nuna', 0.0, 1.3, '"누나 먼저 하라고"', YEL), ('joy', 0.1, 1.8, '"지혜에게 성탄이란?"', None), ('joy', 1.8, 3.15, '"기쁨"', YEL)]
    for k, (ck, a0, b0, t, col) in enumerate(LIVE):
        sz = 120 if t == '"기쁨"' else 84
        T.append(dict(png=text_png(f'e3v_l{k}', [t], 1250, size=sz, **({'color': col} if col else {})), a=E(ck) + a0, b=min(E(ck) + b0, E(ck, True)), fi=0.03, fo=0.03))
    TS = ['낮 12시', '오후 3시', '4시 반', '8시 공연']
    BAR = [('vio2', 'nyc1', 0.0, 0.15), ('nyc1', 'prog', 0.95, 0.95), ('prog', 'lobby', 1.25, 1.25), ('lobby', 'train', 1.65, 1.65), ('train', 'nuna', 1.95, 1.95),
           ('nuna', 'joy', 2.05, 2.05), ('joy', 'meal', 2.1, 2.1), ('meal', 'suit', 2.6, 2.6), ('suit', 'teaser', 2.92, 2.92)]
    for k, (k0, k1, p0, p1) in enumerate(BAR):
        a, b = E(k0), E(k1)
        if p0 == p1:
            T.append(dict(png=route_png(f'e3v_b{k}', p0, stops=TS), a=a, b=b, fi=0.12 if k == 0 else 0.0, fo=0.1 if k == len(BAR) - 1 else 0.0))
        else:
            n = 4
            for q in range(n):
                T.append(dict(png=route_png(f'e3v_b{k}_{q}', p0 + (p1 - p0) * q / (n - 1), stops=TS), a=a + (b - a) * q / n, b=a + (b - a) * (q + 1) / n, fi=0.12 if q == 0 else 0.0, fo=0.0))
    T += [dict(png=text_png('e3v_pop', ['12:00'], 700, size=150, color=YEL), a=E('cello') + 0.15, b=E('nyc1'), fi=0.04),
          dict(png=stamp_png('e3v_night', '그날 밤 · 공연장'), a=E('teaser'), b=E('face')),
          dict(png=text_png('e3v_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 1.4, b=tot)]
    render('20261216_메누하_귀갓길 3편_v20_음악', C, T,
           bgm=dict(src=BGM22, ss=58.0, start=0.0, vol=0.5, voice=1.0, mute=(E('nuna') - 0.2, E('meal'))))
    mix_narration(OUT + '20261216_메누하_귀갓길 3편_v20_음악.mp4', narpos, OUT + '20261216_메누하_귀갓길 3편_v20_완성.mp4')
    print('tot', round(tot, 2), {k: round(e[v], 2) for k, v in I.items()})


def ep3_v19():
    """3편 v19(12/16): 식사·엔딩 나레이션 녹음(nar3e) 넣음. 이하 v18: 대표 "멘트 사이 공간 줄이기, 밥 먹는 곳 나레이션, 마지막 자막 1·2편과 똑같이" → 컷을 나레이션 길이에 맞춰 줄임, 식사·엔딩 나레이션 줄 추가(녹음 전 자막), 엔딩은 2편처럼 공연 장면+예고 나레이션 후 얼굴 클로즈업 1.4초에 끝 문구. 이하 v17: 대표가 보낸 저녁 식사(6:36)·무대 동선 리허설(6:57) 가로 영상 추가(세로로 잘라 씀). 이하 v16: 새로 올라온 IMG_3442(오후 4:56 줄리어드 로비, 리사이틀 끝나고 선물 받는 찬희) 추가, "끝나자마자" 나레이션을 로비부터. 밥 먹는 영상은 폴더에 없음. 이하 v15: 대표 "그래프로 시간 흘러가는 거 좋았는데 지금은 글이 너무 많아 읽기 바쁨" → 장소·남은 시간 글자 전부 빼고 시간 진행 바(낮 12시→오후 3시→4시 반→8시 공연) 하나로. 이하 v14: 대표 "스토리텔링 약함, 신실·지혜 루즈" → 이야기 축 '흩어진 멤버, 공연(8시 무렵)까지 모일 수 있을까':
    장면마다 '공연까지 약 N시간' 카운트다운, 찬희 줄리어드 리사이틀 실제 영상 2개(프로그램·무대), 리허설 현장 목소리 3컷을 1초대로, 기쁨, 전원 집합."""
    M = 0.0
    S, N_ = G3, G3N
    C = []; I = {}
    def add(key, **kw): I[key] = len(C); C.append(kw)
    add('tease', src=S + 'IMG_3428.MOV', t0=22.2, t1=23.45, z=(1.3, 1.55), c=(0.15, 0.85))
    add('rw', src=S + 'IMG_3428.MOV', t0=8.0, t1=20.0, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.3, 1.3), c=(0.15, 0.85))
    add('vio1', src=S + 'IMG_3416.MOV', t0=0.3, t1=1.4, vol=M, z=(1.0, 1.3), c=(0.45, 0.3))
    add('score', src=S + 'IMG_3417.MOV', t0=1.0, t1=2.0, vol=M, z=(1.0, 1.35), c=(0.5, 0.4))
    add('vio2', src=S + 'IMG_3416.MOV', t0=2.0, t1=4.9, vol=M, z=(1.35, 1.15), c=(0.2, 0.3), c2=(0.7, 0.4))
    add('cello', src=S + 'IMG_3417.MOV', t0=12.2, t1=15.8, vol=M, z=(1.0, 1.3), c=(0.5, 0.25))
    add('nyc1', src=N_ + 'IMG_3410.MOV', t0=3.0, t1=4.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.5), c2=(0.5, 0.35))
    add('nyc2', src=N_ + 'IMG_3415.MOV', t0=0.8, t1=2.0, vol=M, z=(1.0, 1.12), c=(0.5, 0.6))
    add('nyc3', src=N_ + 'IMG_3418.MOV', t0=2.0, t1=3.1, vol=M, z=(1.05, 1.05), c=(0.3, 0.5), c2=(0.7, 0.5))
    add('prog', src=N_ + 'chanhee.MOV', t0=0.3, t1=1.5, vol=M, z=(1.0, 1.2), c=(0.5, 0.55))
    add('recital', src=N_ + 'chanhee2.MOV', t0=60.0, t1=61.3, vol=M, z=(1.6, 2.0), c=(0.4, 0.78))
    add('lobby', src='/tmp/claude-0/s/967157151719/scratchpad/gw3/new2/IMG_3442.MOV', t0=12.8, t1=14.2, vol=M, z=(1.0, 1.15), c=(0.5, 0.45))
    add('train', src=N_ + 'IMG_4686.MOV', t0=1.0, t1=2.0, vol=M, z=(1.05, 1.15), c=(0.5, 0.5), c2=(0.6, 0.5))
    add('setting', src=S + 'IMG_3427.MOV', t0=1.0, t1=4.1, vol=M, z=(1.0, 1.15), c=(0.3, 0.6), c2=(0.6, 0.6))
    add('nuna', src=S + 'IMG_3428.MOV', t0=3.95, t1=5.25, z=(1.2, 1.35), c=(0.4, 0.5))
    add('fast', src=S + 'IMG_3428.MOV', t0=121.0, t1=122.55, z=(1.2, 1.35), c=(0.4, 0.5))
    add('hooju', src=S + 'IMG_3428.MOV', t0=417.0, t1=418.2, z=(1.2, 1.35), c=(0.4, 0.5))
    add('joy', src=S + 'IMG_3428.MOV', t0=262.85, t1=266.0, z=(1.05, 1.5), c=(0.3, 0.35))
    add('meal', src='/tmp/claude-0/s/967157151719/scratchpad/gw3/new3/m1.mp4', t0=3.0, t1=5.6, vol=M, land=0.25, z=(1.0, 1.15), c=(0.5, 0.45))
    add('block', src='/tmp/claude-0/s/967157151719/scratchpad/gw3/new3/m2.mp4', t0=0.5, t1=2.3, vol=M, land=0.45, z=(1.0, 1.1), c=(0.5, 0.5))
    add('piano', src=S + 'IMG_3440.MOV', t0=100.0, t1=112.0, vol=M, spd=15.0, z=(1.0, 1.15))
    add('stage', src=S + 'IMG_3438.MOV', t0=3.0, t1=4.2, vol=M, z=(1.2, 1.0))
    add('suit', src=S + 'IMG_5420.MOV', t0=8.0, t1=10.4, vol=M, z=(1.0, 1.3), c=(0.5, 0.4))
    add('teaser', src=S + 'IMG_8590.MOV', t0=5.0, t1=6.6, vol=M, z=(1.15, 1.3), c=(0.45, 0.4))
    add('aud', src=S + 'IMG_8602.MOV', t0=1.0, t1=2.6, vol=M, z=(1.0, 1.08), c=(0.5, 0.9), c2=(0.5, 0.9))
    add('face', src=S + 'IMG_8592.MOV', t0=2.0, t1=3.4, vol=M, z=(1.8, 2.0), c=(0.53, 0.36))
    e = [0]
    for c in C: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    E = lambda k, end=False: e[I[k] + (1 if end else 0)]
    NV = '/tmp/claude-0/s/967157151719/scratchpad/gw/nar3d/'
    G = [('vio1', 0.05), ('vio2', 0.1), ('cello', 0.95), ('nyc1', 0.1), ('prog', 0.1), ('lobby', 0.1), ('setting', 0.1), ('piano', 0.1), ('suit', 0.1)]
    LEN = [1.95, 3.67, 2.43, 3.10, 2.07, 2.12, 2.95, 1.88, 1.75]
    TXT = ['새벽 4시에 잠든 트리오.', '리허설은 오전 10시 반이었는데…', '결국 12시에 허겁지겁 시작.', '오후, 첼리스트 은애는 맨해튼에서.',
           '찬희는 줄리어드 솔로 리사이틀.', '끝나자마자 기차로 공연장까지.', '4시 반, 공연장은 세팅과 리허설 중.', '저녁, 무대가 채워진다.', '그리고, 정장을 입는다.']
    st = [E(k) + d for k, d in G]
    narpos = [(NV + f'L{k}.wav', st[k]) for k in range(len(G))]
    NE = '/tmp/claude-0/s/967157151719/scratchpad/gw/nar3e/'
    T = [dict(png=text_png('e3u_tease', ['"지금 시간이 몇 시지?"'], 1250, size=96, color=YEL), a=0.0, b=E('rw'), fi=0.01, fo=0.01),
         dict(png=text_png('e3u_rw', ['◀◀  그날 아침'], 760, size=84, font=FM, stroke=6), a=E('rw'), b=E('vio1'), fi=0.01, fo=0.01),
         dict(png=text_png('e3u_hook', ['공연 당일,', ('멤버들은 다 모일 수 있을까?', YEL)], 380, size=72), a=E('vio1'), b=E('vio2'), fi=0.1, fo=0.08),
         dict(png=label('e3s', 3), a=E('vio1'), b=E('teaser'), fi=0.1, fo=0.01)]
    for k in range(len(G)):
        T.append(dict(png=nar(f'e3u_n{k}', [TXT[k]], y=1250), a=st[k], b=min(st[k] + LEN[k] + 0.25, st[k + 1] if k + 1 < len(G) else tot)))
    LIVE = [('nuna', 0.0, 1.3, '"누나 먼저 하라고"', YEL), ('fast', 0.0, 1.55, '"조금 더 빨리?"', YEL), ('hooju', 0.0, 1.2, '"후주가 언제 나와요?"', YEL),
            ('joy', 0.1, 1.8, '"지혜에게 성탄이란?"', None), ('joy', 1.8, 3.15, '"기쁨"', YEL)]
    for k, (ck, a0, b0, t, col) in enumerate(LIVE):
        sz = 120 if t == '"기쁨"' else 84
        T.append(dict(png=text_png(f'e3u_l{k}', [t], 1250, size=sz, **({'color': col} if col else {})), a=E(ck) + a0, b=min(E(ck) + b0, E(ck, True)), fi=0.03, fo=0.03))
    # 시간 진행 바: 0=낮 12시, 1=오후 3시, 2=4시 반, 3=8시 공연
    TS = ['낮 12시', '오후 3시', '4시 반', '8시 공연']
    BAR = [('vio2', 'nyc1', 0.0, 0.2), ('nyc1', 'prog', 0.95, 0.95), ('prog', 'lobby', 1.25, 1.25), ('lobby', 'train', 1.65, 1.65), ('train', 'setting', 1.95, 1.95),
           ('setting', 'meal', 2.0, 2.0), ('meal', 'block', 2.6, 2.6), ('block', 'piano', 2.7, 2.7), ('piano', 'suit', 2.78, 2.78), ('suit', 'teaser', 2.92, 2.92)]
    for k, (k0, k1, p0, p1) in enumerate(BAR):
        a, b = E(k0), E(k1)
        if p0 == p1:
            T.append(dict(png=route_png(f'e3u_b{k}', p0, stops=TS), a=a, b=b, fi=0.12 if k == 0 else 0.0, fo=0.1 if k == len(BAR) - 1 else 0.0))
        else:
            n = 6
            for q in range(n):
                T.append(dict(png=route_png(f'e3u_b{k}_{q}', p0 + (p1 - p0) * q / (n - 1), stops=TS), a=a + (b - a) * q / n, b=a + (b - a) * (q + 1) / n, fi=0.12 if (k == 0 and q == 0) else 0.0, fo=0.0))
    T += [dict(png=text_png('e3u_pop', ['12:00'], 700, size=150, color=YEL), a=E('cello') + 0.15, b=E('nyc1'), fi=0.04),
          dict(png=text_png('e3u_chaos', [('리허설 대혼란', YEL)], 700, size=110), a=E('nuna'), b=E('nuna') + 0.9, fi=0.04, fo=0.08),
          dict(png=text_png('e3u_ff', ['▶▶ x15'], 760, size=70, font=FM, stroke=6), a=E('piano'), b=E('stage'), fi=0.03),
          dict(png=nar('e3u_meal', ['도착하자마자, 일단 밥부터.'], y=1250), a=E('meal') + 0.1, b=E('block')),
          dict(png=nar('e3u_last', ['그리고 드디어, 공연이 시작된다.'], y=1250), a=E('teaser') + 0.1, b=E('face')),
          dict(png=stamp_png('e3u_night', '그날 밤 · 공연장'), a=E('teaser'), b=E('face')),
          dict(png=text_png('e3u_all', [('전원 집합', YEL)], 700, size=120), a=E('suit') + 0.3, b=E('teaser'), fi=0.05),
          dict(png=text_png('e3u_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 1.4, b=tot)]
    render('20261216_메누하_귀갓길 3편_v19_음악', C, T,
           bgm=dict(src=BGM22, ss=58.0, start=E('vio1') - 0.05, vol=0.5, voice=1.0, mute=(E('nuna') - 0.2, E('piano') - 0.1)))
    narpos += [(NE + 'M.wav', E('meal') + 0.1), (NE + 'E.wav', E('teaser') + 0.1)]
    mix_narration(OUT + '20261216_메누하_귀갓길 3편_v19_음악.mp4', narpos, OUT + '20261216_메누하_귀갓길 3편_v19_완성.mp4')
    print('tot', round(tot, 2), {k: round(e[v], 2) for k, v in I.items()})


def ep3_v18():
    """3편 v18(12/16): 대표 "멘트 사이 공간 줄이기, 밥 먹는 곳 나레이션, 마지막 자막 1·2편과 똑같이" → 컷을 나레이션 길이에 맞춰 줄임, 식사·엔딩 나레이션 줄 추가(녹음 전 자막), 엔딩은 2편처럼 공연 장면+예고 나레이션 후 얼굴 클로즈업 1.4초에 끝 문구. 이하 v17: 대표가 보낸 저녁 식사(6:36)·무대 동선 리허설(6:57) 가로 영상 추가(세로로 잘라 씀). 이하 v16: 새로 올라온 IMG_3442(오후 4:56 줄리어드 로비, 리사이틀 끝나고 선물 받는 찬희) 추가, "끝나자마자" 나레이션을 로비부터. 밥 먹는 영상은 폴더에 없음. 이하 v15: 대표 "그래프로 시간 흘러가는 거 좋았는데 지금은 글이 너무 많아 읽기 바쁨" → 장소·남은 시간 글자 전부 빼고 시간 진행 바(낮 12시→오후 3시→4시 반→8시 공연) 하나로. 이하 v14: 대표 "스토리텔링 약함, 신실·지혜 루즈" → 이야기 축 '흩어진 멤버, 공연(8시 무렵)까지 모일 수 있을까':
    장면마다 '공연까지 약 N시간' 카운트다운, 찬희 줄리어드 리사이틀 실제 영상 2개(프로그램·무대), 리허설 현장 목소리 3컷을 1초대로, 기쁨, 전원 집합."""
    M = 0.0
    S, N_ = G3, G3N
    C = []; I = {}
    def add(key, **kw): I[key] = len(C); C.append(kw)
    add('tease', src=S + 'IMG_3428.MOV', t0=22.2, t1=23.45, z=(1.3, 1.55), c=(0.15, 0.85))
    add('rw', src=S + 'IMG_3428.MOV', t0=8.0, t1=20.0, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.3, 1.3), c=(0.15, 0.85))
    add('vio1', src=S + 'IMG_3416.MOV', t0=0.3, t1=1.4, vol=M, z=(1.0, 1.3), c=(0.45, 0.3))
    add('score', src=S + 'IMG_3417.MOV', t0=1.0, t1=2.0, vol=M, z=(1.0, 1.35), c=(0.5, 0.4))
    add('vio2', src=S + 'IMG_3416.MOV', t0=2.0, t1=4.9, vol=M, z=(1.35, 1.15), c=(0.2, 0.3), c2=(0.7, 0.4))
    add('cello', src=S + 'IMG_3417.MOV', t0=12.2, t1=15.8, vol=M, z=(1.0, 1.3), c=(0.5, 0.25))
    add('nyc1', src=N_ + 'IMG_3410.MOV', t0=3.0, t1=4.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.5), c2=(0.5, 0.35))
    add('nyc2', src=N_ + 'IMG_3415.MOV', t0=0.8, t1=2.0, vol=M, z=(1.0, 1.12), c=(0.5, 0.6))
    add('nyc3', src=N_ + 'IMG_3418.MOV', t0=2.0, t1=3.1, vol=M, z=(1.05, 1.05), c=(0.3, 0.5), c2=(0.7, 0.5))
    add('prog', src=N_ + 'chanhee.MOV', t0=0.3, t1=1.5, vol=M, z=(1.0, 1.2), c=(0.5, 0.55))
    add('recital', src=N_ + 'chanhee2.MOV', t0=60.0, t1=61.3, vol=M, z=(1.6, 2.0), c=(0.4, 0.78))
    add('lobby', src='/tmp/claude-0/s/967157151719/scratchpad/gw3/new2/IMG_3442.MOV', t0=12.8, t1=14.2, vol=M, z=(1.0, 1.15), c=(0.5, 0.45))
    add('train', src=N_ + 'IMG_4686.MOV', t0=1.0, t1=2.0, vol=M, z=(1.05, 1.15), c=(0.5, 0.5), c2=(0.6, 0.5))
    add('setting', src=S + 'IMG_3427.MOV', t0=1.0, t1=4.1, vol=M, z=(1.0, 1.15), c=(0.3, 0.6), c2=(0.6, 0.6))
    add('nuna', src=S + 'IMG_3428.MOV', t0=3.95, t1=5.25, z=(1.2, 1.35), c=(0.4, 0.5))
    add('fast', src=S + 'IMG_3428.MOV', t0=121.0, t1=122.55, z=(1.2, 1.35), c=(0.4, 0.5))
    add('hooju', src=S + 'IMG_3428.MOV', t0=417.0, t1=418.2, z=(1.2, 1.35), c=(0.4, 0.5))
    add('joy', src=S + 'IMG_3428.MOV', t0=262.85, t1=266.0, z=(1.05, 1.5), c=(0.3, 0.35))
    add('meal', src='/tmp/claude-0/s/967157151719/scratchpad/gw3/new3/m1.mp4', t0=3.0, t1=5.6, vol=M, land=0.25, z=(1.0, 1.15), c=(0.5, 0.45))
    add('block', src='/tmp/claude-0/s/967157151719/scratchpad/gw3/new3/m2.mp4', t0=0.5, t1=2.3, vol=M, land=0.45, z=(1.0, 1.1), c=(0.5, 0.5))
    add('piano', src=S + 'IMG_3440.MOV', t0=100.0, t1=112.0, vol=M, spd=15.0, z=(1.0, 1.15))
    add('stage', src=S + 'IMG_3438.MOV', t0=3.0, t1=4.2, vol=M, z=(1.2, 1.0))
    add('suit', src=S + 'IMG_5420.MOV', t0=8.0, t1=10.4, vol=M, z=(1.0, 1.3), c=(0.5, 0.4))
    add('teaser', src=S + 'IMG_8590.MOV', t0=5.0, t1=6.6, vol=M, z=(1.15, 1.3), c=(0.45, 0.4))
    add('aud', src=S + 'IMG_8602.MOV', t0=1.0, t1=2.6, vol=M, z=(1.0, 1.08), c=(0.5, 0.9), c2=(0.5, 0.9))
    add('face', src=S + 'IMG_8592.MOV', t0=2.0, t1=3.4, vol=M, z=(1.8, 2.0), c=(0.53, 0.36))
    e = [0]
    for c in C: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    E = lambda k, end=False: e[I[k] + (1 if end else 0)]
    NV = '/tmp/claude-0/s/967157151719/scratchpad/gw/nar3d/'
    G = [('vio1', 0.05), ('vio2', 0.1), ('cello', 0.95), ('nyc1', 0.1), ('prog', 0.1), ('lobby', 0.1), ('setting', 0.1), ('piano', 0.1), ('suit', 0.1)]
    LEN = [1.95, 3.67, 2.43, 3.10, 2.07, 2.12, 2.95, 1.88, 1.75]
    TXT = ['새벽 4시에 잠든 트리오.', '리허설은 오전 10시 반이었는데…', '결국 12시에 허겁지겁 시작.', '오후, 첼리스트 은애는 맨해튼에서.',
           '찬희는 줄리어드 솔로 리사이틀.', '끝나자마자 기차로 공연장까지.', '4시 반, 공연장은 세팅과 리허설 중.', '저녁, 무대가 채워진다.', '그리고, 정장을 입는다.']
    st = [E(k) + d for k, d in G]
    narpos = [(NV + f'L{k}.wav', st[k]) for k in range(len(G))]
    T = [dict(png=text_png('e3t_tease', ['"지금 시간이 몇 시지?"'], 1250, size=96, color=YEL), a=0.0, b=E('rw'), fi=0.01, fo=0.01),
         dict(png=text_png('e3t_rw', ['◀◀  그날 아침'], 760, size=84, font=FM, stroke=6), a=E('rw'), b=E('vio1'), fi=0.01, fo=0.01),
         dict(png=text_png('e3t_hook', ['공연 당일,', ('멤버들은 다 모일 수 있을까?', YEL)], 380, size=72), a=E('vio1'), b=E('vio2'), fi=0.1, fo=0.08),
         dict(png=label('e3s', 3), a=E('vio1'), b=E('teaser'), fi=0.1, fo=0.01)]
    for k in range(len(G)):
        T.append(dict(png=nar(f'e3t_n{k}', [TXT[k]], y=1250), a=st[k], b=min(st[k] + LEN[k] + 0.25, st[k + 1] if k + 1 < len(G) else tot)))
    LIVE = [('nuna', 0.0, 1.3, '"누나 먼저 하라고"', YEL), ('fast', 0.0, 1.55, '"조금 더 빨리?"', YEL), ('hooju', 0.0, 1.2, '"후주가 언제 나와요?"', YEL),
            ('joy', 0.1, 1.8, '"지혜에게 성탄이란?"', None), ('joy', 1.8, 3.15, '"기쁨"', YEL)]
    for k, (ck, a0, b0, t, col) in enumerate(LIVE):
        sz = 120 if t == '"기쁨"' else 84
        T.append(dict(png=text_png(f'e3t_l{k}', [t], 1250, size=sz, **({'color': col} if col else {})), a=E(ck) + a0, b=min(E(ck) + b0, E(ck, True)), fi=0.03, fo=0.03))
    # 시간 진행 바: 0=낮 12시, 1=오후 3시, 2=4시 반, 3=8시 공연
    TS = ['낮 12시', '오후 3시', '4시 반', '8시 공연']
    BAR = [('vio2', 'nyc1', 0.0, 0.2), ('nyc1', 'prog', 0.95, 0.95), ('prog', 'lobby', 1.25, 1.25), ('lobby', 'train', 1.65, 1.65), ('train', 'setting', 1.95, 1.95),
           ('setting', 'meal', 2.0, 2.0), ('meal', 'block', 2.6, 2.6), ('block', 'piano', 2.7, 2.7), ('piano', 'suit', 2.78, 2.78), ('suit', 'teaser', 2.92, 2.92)]
    for k, (k0, k1, p0, p1) in enumerate(BAR):
        a, b = E(k0), E(k1)
        if p0 == p1:
            T.append(dict(png=route_png(f'e3t_b{k}', p0, stops=TS), a=a, b=b, fi=0.12 if k == 0 else 0.0, fo=0.1 if k == len(BAR) - 1 else 0.0))
        else:
            n = 6
            for q in range(n):
                T.append(dict(png=route_png(f'e3t_b{k}_{q}', p0 + (p1 - p0) * q / (n - 1), stops=TS), a=a + (b - a) * q / n, b=a + (b - a) * (q + 1) / n, fi=0.12 if (k == 0 and q == 0) else 0.0, fo=0.0))
    T += [dict(png=text_png('e3t_pop', ['12:00'], 700, size=150, color=YEL), a=E('cello') + 0.15, b=E('nyc1'), fi=0.04),
          dict(png=text_png('e3t_chaos', [('리허설 대혼란', YEL)], 700, size=110), a=E('nuna'), b=E('nuna') + 0.9, fi=0.04, fo=0.08),
          dict(png=text_png('e3t_ff', ['▶▶ x15'], 760, size=70, font=FM, stroke=6), a=E('piano'), b=E('stage'), fi=0.03),
          dict(png=nar('e3t_meal', ['도착하자마자, 일단 밥부터.'], y=1250), a=E('meal') + 0.1, b=E('block')),
          dict(png=nar('e3t_last', ['그리고 드디어, 공연이 시작된다.'], y=1250), a=E('teaser') + 0.1, b=E('face')),
          dict(png=stamp_png('e3t_night', '그날 밤 · 공연장'), a=E('teaser'), b=E('face')),
          dict(png=text_png('e3t_all', [('전원 집합', YEL)], 700, size=120), a=E('suit') + 0.3, b=E('teaser'), fi=0.05),
          dict(png=text_png('e3t_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 1.4, b=tot)]
    render('20261216_메누하_귀갓길 3편_v18_음악', C, T,
           bgm=dict(src=BGM22, ss=58.0, start=E('vio1') - 0.05, vol=0.5, voice=1.0, mute=(E('nuna') - 0.2, E('piano') - 0.1)))
    mix_narration(OUT + '20261216_메누하_귀갓길 3편_v18_음악.mp4', narpos, OUT + '20261216_메누하_귀갓길 3편_v18_완성.mp4')
    print('tot', round(tot, 2), {k: round(e[v], 2) for k, v in I.items()})


def ep3_v17():
    """3편 v17(12/16): 대표가 보낸 저녁 식사(6:36)·무대 동선 리허설(6:57) 가로 영상 추가(세로로 잘라 씀). 이하 v16: 새로 올라온 IMG_3442(오후 4:56 줄리어드 로비, 리사이틀 끝나고 선물 받는 찬희) 추가, "끝나자마자" 나레이션을 로비부터. 밥 먹는 영상은 폴더에 없음. 이하 v15: 대표 "그래프로 시간 흘러가는 거 좋았는데 지금은 글이 너무 많아 읽기 바쁨" → 장소·남은 시간 글자 전부 빼고 시간 진행 바(낮 12시→오후 3시→4시 반→8시 공연) 하나로. 이하 v14: 대표 "스토리텔링 약함, 신실·지혜 루즈" → 이야기 축 '흩어진 멤버, 공연(8시 무렵)까지 모일 수 있을까':
    장면마다 '공연까지 약 N시간' 카운트다운, 찬희 줄리어드 리사이틀 실제 영상 2개(프로그램·무대), 리허설 현장 목소리 3컷을 1초대로, 기쁨, 전원 집합."""
    M = 0.0
    S, N_ = G3, G3N
    C = []; I = {}
    def add(key, **kw): I[key] = len(C); C.append(kw)
    add('tease', src=S + 'IMG_3428.MOV', t0=22.2, t1=23.45, z=(1.3, 1.55), c=(0.15, 0.85))
    add('rw', src=S + 'IMG_3428.MOV', t0=8.0, t1=20.0, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.3, 1.3), c=(0.15, 0.85))
    add('vio1', src=S + 'IMG_3416.MOV', t0=0.3, t1=1.4, vol=M, z=(1.0, 1.3), c=(0.45, 0.3))
    add('score', src=S + 'IMG_3417.MOV', t0=1.0, t1=2.0, vol=M, z=(1.0, 1.35), c=(0.5, 0.4))
    add('vio2', src=S + 'IMG_3416.MOV', t0=2.0, t1=4.9, vol=M, z=(1.35, 1.15), c=(0.2, 0.3), c2=(0.7, 0.4))
    add('cello', src=S + 'IMG_3417.MOV', t0=12.2, t1=15.8, vol=M, z=(1.0, 1.3), c=(0.5, 0.25))
    add('nyc1', src=N_ + 'IMG_3410.MOV', t0=3.0, t1=4.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.5), c2=(0.5, 0.35))
    add('nyc2', src=N_ + 'IMG_3415.MOV', t0=0.8, t1=2.4, vol=M, z=(1.0, 1.12), c=(0.5, 0.6))
    add('nyc3', src=N_ + 'IMG_3418.MOV', t0=2.0, t1=3.4, vol=M, z=(1.05, 1.05), c=(0.3, 0.5), c2=(0.7, 0.5))
    add('prog', src=N_ + 'chanhee.MOV', t0=0.3, t1=1.5, vol=M, z=(1.0, 1.2), c=(0.5, 0.55))
    add('recital', src=N_ + 'chanhee2.MOV', t0=60.0, t1=62.4, vol=M, z=(1.6, 2.0), c=(0.4, 0.78))
    add('lobby', src='/tmp/claude-0/s/967157151719/scratchpad/gw3/new2/IMG_3442.MOV', t0=12.8, t1=15.3, vol=M, z=(1.0, 1.15), c=(0.5, 0.45))
    add('train', src=N_ + 'IMG_4686.MOV', t0=1.0, t1=3.6, vol=M, z=(1.05, 1.15), c=(0.5, 0.5), c2=(0.6, 0.5))
    add('setting', src=S + 'IMG_3427.MOV', t0=1.0, t1=4.2, vol=M, z=(1.0, 1.15), c=(0.3, 0.6), c2=(0.6, 0.6))
    add('nuna', src=S + 'IMG_3428.MOV', t0=3.95, t1=5.25, z=(1.2, 1.35), c=(0.4, 0.5))
    add('fast', src=S + 'IMG_3428.MOV', t0=121.0, t1=122.55, z=(1.2, 1.35), c=(0.4, 0.5))
    add('hooju', src=S + 'IMG_3428.MOV', t0=417.0, t1=418.2, z=(1.2, 1.35), c=(0.4, 0.5))
    add('joy', src=S + 'IMG_3428.MOV', t0=262.85, t1=266.0, z=(1.05, 1.5), c=(0.3, 0.35))
    add('meal', src='/tmp/claude-0/s/967157151719/scratchpad/gw3/new3/m1.mp4', t0=3.0, t1=5.6, vol=M, land=0.25, z=(1.0, 1.15), c=(0.5, 0.45))
    add('block', src='/tmp/claude-0/s/967157151719/scratchpad/gw3/new3/m2.mp4', t0=0.5, t1=2.3, vol=M, land=0.45, z=(1.0, 1.1), c=(0.5, 0.5))
    add('piano', src=S + 'IMG_3440.MOV', t0=100.0, t1=130.0, vol=M, spd=15.0, z=(1.0, 1.15))
    add('stage', src=S + 'IMG_3438.MOV', t0=3.0, t1=4.2, vol=M, z=(1.2, 1.0))
    add('suit', src=S + 'IMG_5420.MOV', t0=8.0, t1=10.4, vol=M, z=(1.0, 1.3), c=(0.5, 0.4))
    add('teaser', src=S + 'IMG_8590.MOV', t0=5.0, t1=6.0, vol=M, z=(1.15, 1.25))
    add('aud', src=S + 'IMG_8602.MOV', t0=1.0, t1=3.5, vol=M, z=(1.0, 1.12), c=(0.5, 0.9), c2=(0.5, 0.9))
    e = [0]
    for c in C: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    E = lambda k, end=False: e[I[k] + (1 if end else 0)]
    NV = '/tmp/claude-0/s/967157151719/scratchpad/gw/nar3d/'
    G = [('vio1', 0.05), ('vio2', 0.1), ('cello', 0.95), ('nyc1', 0.1), ('prog', 0.1), ('lobby', 0.1), ('setting', 0.1), ('piano', 0.1), ('suit', 0.1)]
    LEN = [1.95, 3.67, 2.43, 3.10, 2.07, 2.12, 2.95, 1.88, 1.75]
    TXT = ['새벽 4시에 잠든 트리오.', '리허설은 오전 10시 반이었는데…', '결국 12시에 허겁지겁 시작.', '오후, 첼리스트 은애는 맨해튼에서.',
           '찬희는 줄리어드 솔로 리사이틀.', '끝나자마자 기차로 공연장까지.', '4시 반, 공연장은 세팅과 리허설 중.', '저녁, 무대가 채워진다.', '그리고, 정장을 입는다.']
    st = [E(k) + d for k, d in G]
    narpos = [(NV + f'L{k}.wav', st[k]) for k in range(len(G))]
    T = [dict(png=text_png('e3s_tease', ['"지금 시간이 몇 시지?"'], 1250, size=96, color=YEL), a=0.0, b=E('rw'), fi=0.01, fo=0.01),
         dict(png=text_png('e3s_rw', ['◀◀  그날 아침'], 760, size=84, font=FM, stroke=6), a=E('rw'), b=E('vio1'), fi=0.01, fo=0.01),
         dict(png=text_png('e3s_hook', ['공연 당일,', ('멤버들은 다 모일 수 있을까?', YEL)], 380, size=72), a=E('vio1'), b=E('vio2'), fi=0.1, fo=0.08),
         dict(png=label('e3s', 3), a=E('vio1'), b=E('teaser'), fi=0.1, fo=0.01)]
    for k in range(len(G)):
        T.append(dict(png=nar(f'e3s_n{k}', [TXT[k]], y=1250), a=st[k], b=min(st[k] + LEN[k] + 0.25, st[k + 1] if k + 1 < len(G) else tot)))
    LIVE = [('nuna', 0.0, 1.3, '"누나 먼저 하라고"', YEL), ('fast', 0.0, 1.55, '"조금 더 빨리?"', YEL), ('hooju', 0.0, 1.2, '"후주가 언제 나와요?"', YEL),
            ('joy', 0.1, 1.8, '"지혜에게 성탄이란?"', None), ('joy', 1.8, 3.15, '"기쁨"', YEL)]
    for k, (ck, a0, b0, t, col) in enumerate(LIVE):
        sz = 120 if t == '"기쁨"' else 84
        T.append(dict(png=text_png(f'e3s_l{k}', [t], 1250, size=sz, **({'color': col} if col else {})), a=E(ck) + a0, b=min(E(ck) + b0, E(ck, True)), fi=0.03, fo=0.03))
    # 시간 진행 바: 0=낮 12시, 1=오후 3시, 2=4시 반, 3=8시 공연
    TS = ['낮 12시', '오후 3시', '4시 반', '8시 공연']
    BAR = [('vio2', 'nyc1', 0.0, 0.2), ('nyc1', 'prog', 0.95, 0.95), ('prog', 'lobby', 1.25, 1.25), ('lobby', 'train', 1.65, 1.65), ('train', 'setting', 1.95, 1.95),
           ('setting', 'meal', 2.0, 2.0), ('meal', 'block', 2.6, 2.6), ('block', 'piano', 2.7, 2.7), ('piano', 'suit', 2.78, 2.78), ('suit', 'teaser', 2.92, 2.92)]
    for k, (k0, k1, p0, p1) in enumerate(BAR):
        a, b = E(k0), E(k1)
        if p0 == p1:
            T.append(dict(png=route_png(f'e3s_b{k}', p0, stops=TS), a=a, b=b, fi=0.12 if k == 0 else 0.0, fo=0.1 if k == len(BAR) - 1 else 0.0))
        else:
            n = 6
            for q in range(n):
                T.append(dict(png=route_png(f'e3s_b{k}_{q}', p0 + (p1 - p0) * q / (n - 1), stops=TS), a=a + (b - a) * q / n, b=a + (b - a) * (q + 1) / n, fi=0.12 if (k == 0 and q == 0) else 0.0, fo=0.0))
    T += [dict(png=text_png('e3s_pop', ['12:00'], 700, size=150, color=YEL), a=E('cello') + 0.15, b=E('nyc1'), fi=0.04),
          dict(png=text_png('e3s_chaos', [('리허설 대혼란', YEL)], 700, size=110), a=E('nuna'), b=E('nuna') + 0.9, fi=0.04, fo=0.08),
          dict(png=text_png('e3s_ff', ['▶▶ x15'], 760, size=70, font=FM, stroke=6), a=E('piano'), b=E('stage'), fi=0.03),
          dict(png=nar('e3s_meal', ['도착하자마자, 일단 밥부터.'], y=1250), a=E('meal') + 0.1, b=E('block')),
          dict(png=text_png('e3s_all', [('전원 집합', YEL)], 700, size=120), a=E('suit') + 0.3, b=E('teaser'), fi=0.05),
          dict(png=text_png('e3s_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 2.5, b=tot)]
    render('20261216_메누하_귀갓길 3편_v17_음악', C, T,
           bgm=dict(src=BGM22, ss=58.0, start=E('vio1') - 0.05, vol=0.5, voice=1.0, mute=(E('nuna') - 0.2, E('piano') - 0.1)))
    mix_narration(OUT + '20261216_메누하_귀갓길 3편_v17_음악.mp4', narpos, OUT + '20261216_메누하_귀갓길 3편_v17_완성.mp4')
    print('tot', round(tot, 2), {k: round(e[v], 2) for k, v in I.items()})


def ep3_v16():
    """3편 v16(12/16): 새로 올라온 IMG_3442(오후 4:56 줄리어드 로비, 리사이틀 끝나고 선물 받는 찬희) 추가, "끝나자마자" 나레이션을 로비부터. 밥 먹는 영상은 폴더에 없음. 이하 v15: 대표 "그래프로 시간 흘러가는 거 좋았는데 지금은 글이 너무 많아 읽기 바쁨" → 장소·남은 시간 글자 전부 빼고 시간 진행 바(낮 12시→오후 3시→4시 반→8시 공연) 하나로. 이하 v14: 대표 "스토리텔링 약함, 신실·지혜 루즈" → 이야기 축 '흩어진 멤버, 공연(8시 무렵)까지 모일 수 있을까':
    장면마다 '공연까지 약 N시간' 카운트다운, 찬희 줄리어드 리사이틀 실제 영상 2개(프로그램·무대), 리허설 현장 목소리 3컷을 1초대로, 기쁨, 전원 집합."""
    M = 0.0
    S, N_ = G3, G3N
    C = []; I = {}
    def add(key, **kw): I[key] = len(C); C.append(kw)
    add('tease', src=S + 'IMG_3428.MOV', t0=22.2, t1=23.45, z=(1.3, 1.55), c=(0.15, 0.85))
    add('rw', src=S + 'IMG_3428.MOV', t0=8.0, t1=20.0, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.3, 1.3), c=(0.15, 0.85))
    add('vio1', src=S + 'IMG_3416.MOV', t0=0.3, t1=1.4, vol=M, z=(1.0, 1.3), c=(0.45, 0.3))
    add('score', src=S + 'IMG_3417.MOV', t0=1.0, t1=2.0, vol=M, z=(1.0, 1.35), c=(0.5, 0.4))
    add('vio2', src=S + 'IMG_3416.MOV', t0=2.0, t1=4.9, vol=M, z=(1.35, 1.15), c=(0.2, 0.3), c2=(0.7, 0.4))
    add('cello', src=S + 'IMG_3417.MOV', t0=12.2, t1=15.8, vol=M, z=(1.0, 1.3), c=(0.5, 0.25))
    add('nyc1', src=N_ + 'IMG_3410.MOV', t0=3.0, t1=4.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.5), c2=(0.5, 0.35))
    add('nyc2', src=N_ + 'IMG_3415.MOV', t0=0.8, t1=2.4, vol=M, z=(1.0, 1.12), c=(0.5, 0.6))
    add('nyc3', src=N_ + 'IMG_3418.MOV', t0=2.0, t1=3.4, vol=M, z=(1.05, 1.05), c=(0.3, 0.5), c2=(0.7, 0.5))
    add('prog', src=N_ + 'chanhee.MOV', t0=0.3, t1=1.5, vol=M, z=(1.0, 1.2), c=(0.5, 0.55))
    add('recital', src=N_ + 'chanhee2.MOV', t0=60.0, t1=62.4, vol=M, z=(1.6, 2.0), c=(0.4, 0.78))
    add('lobby', src='/tmp/claude-0/s/967157151719/scratchpad/gw3/new2/IMG_3442.MOV', t0=12.8, t1=15.3, vol=M, z=(1.0, 1.15), c=(0.5, 0.45))
    add('train', src=N_ + 'IMG_4686.MOV', t0=1.0, t1=3.6, vol=M, z=(1.05, 1.15), c=(0.5, 0.5), c2=(0.6, 0.5))
    add('setting', src=S + 'IMG_3427.MOV', t0=1.0, t1=4.2, vol=M, z=(1.0, 1.15), c=(0.3, 0.6), c2=(0.6, 0.6))
    add('nuna', src=S + 'IMG_3428.MOV', t0=3.95, t1=5.25, z=(1.2, 1.35), c=(0.4, 0.5))
    add('fast', src=S + 'IMG_3428.MOV', t0=121.0, t1=122.55, z=(1.2, 1.35), c=(0.4, 0.5))
    add('hooju', src=S + 'IMG_3428.MOV', t0=417.0, t1=418.2, z=(1.2, 1.35), c=(0.4, 0.5))
    add('joy', src=S + 'IMG_3428.MOV', t0=262.85, t1=266.0, z=(1.05, 1.5), c=(0.3, 0.35))
    add('piano', src=S + 'IMG_3440.MOV', t0=100.0, t1=130.0, vol=M, spd=15.0, z=(1.0, 1.15))
    add('stage', src=S + 'IMG_3438.MOV', t0=3.0, t1=4.2, vol=M, z=(1.2, 1.0))
    add('suit', src=S + 'IMG_5420.MOV', t0=8.0, t1=10.4, vol=M, z=(1.0, 1.3), c=(0.5, 0.4))
    add('teaser', src=S + 'IMG_8590.MOV', t0=5.0, t1=6.0, vol=M, z=(1.15, 1.25))
    add('aud', src=S + 'IMG_8602.MOV', t0=1.0, t1=3.5, vol=M, z=(1.0, 1.12), c=(0.5, 0.9), c2=(0.5, 0.9))
    e = [0]
    for c in C: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    E = lambda k, end=False: e[I[k] + (1 if end else 0)]
    NV = '/tmp/claude-0/s/967157151719/scratchpad/gw/nar3d/'
    G = [('vio1', 0.05), ('vio2', 0.1), ('cello', 0.95), ('nyc1', 0.1), ('prog', 0.1), ('lobby', 0.1), ('setting', 0.1), ('piano', 0.1), ('suit', 0.1)]
    LEN = [1.95, 3.67, 2.43, 3.10, 2.07, 2.12, 2.95, 1.88, 1.75]
    TXT = ['새벽 4시에 잠든 트리오.', '리허설은 오전 10시 반이었는데…', '결국 12시에 허겁지겁 시작.', '오후, 첼리스트 은애는 맨해튼에서.',
           '찬희는 줄리어드 솔로 리사이틀.', '끝나자마자 기차로 공연장까지.', '4시 반, 공연장은 세팅과 리허설 중.', '저녁, 무대가 채워진다.', '그리고, 정장을 입는다.']
    st = [E(k) + d for k, d in G]
    narpos = [(NV + f'L{k}.wav', st[k]) for k in range(len(G))]
    T = [dict(png=text_png('e3r_tease', ['"지금 시간이 몇 시지?"'], 1250, size=96, color=YEL), a=0.0, b=E('rw'), fi=0.01, fo=0.01),
         dict(png=text_png('e3r_rw', ['◀◀  그날 아침'], 760, size=84, font=FM, stroke=6), a=E('rw'), b=E('vio1'), fi=0.01, fo=0.01),
         dict(png=text_png('e3r_hook', ['공연 당일,', ('멤버들은 다 모일 수 있을까?', YEL)], 380, size=72), a=E('vio1'), b=E('vio2'), fi=0.1, fo=0.08),
         dict(png=label('e3r', 3), a=E('vio1'), b=E('teaser'), fi=0.1, fo=0.01)]
    for k in range(len(G)):
        T.append(dict(png=nar(f'e3r_n{k}', [TXT[k]], y=1250), a=st[k], b=min(st[k] + LEN[k] + 0.25, st[k + 1] if k + 1 < len(G) else tot)))
    LIVE = [('nuna', 0.0, 1.3, '"누나 먼저 하라고"', YEL), ('fast', 0.0, 1.55, '"조금 더 빨리?"', YEL), ('hooju', 0.0, 1.2, '"후주가 언제 나와요?"', YEL),
            ('joy', 0.1, 1.8, '"지혜에게 성탄이란?"', None), ('joy', 1.8, 3.15, '"기쁨"', YEL)]
    for k, (ck, a0, b0, t, col) in enumerate(LIVE):
        sz = 120 if t == '"기쁨"' else 84
        T.append(dict(png=text_png(f'e3r_l{k}', [t], 1250, size=sz, **({'color': col} if col else {})), a=E(ck) + a0, b=min(E(ck) + b0, E(ck, True)), fi=0.03, fo=0.03))
    # 시간 진행 바: 0=낮 12시, 1=오후 3시, 2=4시 반, 3=8시 공연
    TS = ['낮 12시', '오후 3시', '4시 반', '8시 공연']
    BAR = [('vio2', 'nyc1', 0.0, 0.2), ('nyc1', 'prog', 0.95, 0.95), ('prog', 'lobby', 1.25, 1.25), ('lobby', 'train', 1.65, 1.65), ('train', 'setting', 1.95, 1.95),
           ('setting', 'piano', 2.0, 2.0), ('piano', 'suit', 2.78, 2.78), ('suit', 'teaser', 2.92, 2.92)]
    for k, (k0, k1, p0, p1) in enumerate(BAR):
        a, b = E(k0), E(k1)
        if p0 == p1:
            T.append(dict(png=route_png(f'e3r_b{k}', p0, stops=TS), a=a, b=b, fi=0.12 if k == 0 else 0.0, fo=0.1 if k == len(BAR) - 1 else 0.0))
        else:
            n = 6
            for q in range(n):
                T.append(dict(png=route_png(f'e3r_b{k}_{q}', p0 + (p1 - p0) * q / (n - 1), stops=TS), a=a + (b - a) * q / n, b=a + (b - a) * (q + 1) / n, fi=0.12 if (k == 0 and q == 0) else 0.0, fo=0.0))
    T += [dict(png=text_png('e3r_pop', ['12:00'], 700, size=150, color=YEL), a=E('cello') + 0.15, b=E('nyc1'), fi=0.04),
          dict(png=text_png('e3r_chaos', [('리허설 대혼란', YEL)], 700, size=110), a=E('nuna'), b=E('nuna') + 0.9, fi=0.04, fo=0.08),
          dict(png=text_png('e3r_ff', ['▶▶ x15'], 760, size=70, font=FM, stroke=6), a=E('piano'), b=E('stage'), fi=0.03),
          dict(png=text_png('e3r_all', [('전원 집합', YEL)], 700, size=120), a=E('suit') + 0.3, b=E('teaser'), fi=0.05),
          dict(png=text_png('e3r_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 2.5, b=tot)]
    render('20261216_메누하_귀갓길 3편_v16_음악', C, T,
           bgm=dict(src=BGM22, ss=58.0, start=E('vio1') - 0.05, vol=0.5, voice=1.0, mute=(E('nuna') - 0.2, E('piano') - 0.1)))
    mix_narration(OUT + '20261216_메누하_귀갓길 3편_v16_음악.mp4', narpos, OUT + '20261216_메누하_귀갓길 3편_v16_완성.mp4')
    print('tot', round(tot, 2), {k: round(e[v], 2) for k, v in I.items()})


def ep3_v15():
    """3편 v15(12/16): 대표 "그래프로 시간 흘러가는 거 좋았는데 지금은 글이 너무 많아 읽기 바쁨" → 장소·남은 시간 글자 전부 빼고 시간 진행 바(낮 12시→오후 3시→4시 반→8시 공연) 하나로. 이하 v14: 대표 "스토리텔링 약함, 신실·지혜 루즈" → 이야기 축 '흩어진 멤버, 공연(8시 무렵)까지 모일 수 있을까':
    장면마다 '공연까지 약 N시간' 카운트다운, 찬희 줄리어드 리사이틀 실제 영상 2개(프로그램·무대), 리허설 현장 목소리 3컷을 1초대로, 기쁨, 전원 집합."""
    M = 0.0
    S, N_ = G3, G3N
    C = []; I = {}
    def add(key, **kw): I[key] = len(C); C.append(kw)
    add('tease', src=S + 'IMG_3428.MOV', t0=22.2, t1=23.45, z=(1.3, 1.55), c=(0.15, 0.85))
    add('rw', src=S + 'IMG_3428.MOV', t0=8.0, t1=20.0, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.3, 1.3), c=(0.15, 0.85))
    add('vio1', src=S + 'IMG_3416.MOV', t0=0.3, t1=1.4, vol=M, z=(1.0, 1.3), c=(0.45, 0.3))
    add('score', src=S + 'IMG_3417.MOV', t0=1.0, t1=2.0, vol=M, z=(1.0, 1.35), c=(0.5, 0.4))
    add('vio2', src=S + 'IMG_3416.MOV', t0=2.0, t1=4.9, vol=M, z=(1.35, 1.15), c=(0.2, 0.3), c2=(0.7, 0.4))
    add('cello', src=S + 'IMG_3417.MOV', t0=12.2, t1=15.8, vol=M, z=(1.0, 1.3), c=(0.5, 0.25))
    add('nyc1', src=N_ + 'IMG_3410.MOV', t0=3.0, t1=4.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.5), c2=(0.5, 0.35))
    add('nyc2', src=N_ + 'IMG_3415.MOV', t0=0.8, t1=2.4, vol=M, z=(1.0, 1.12), c=(0.5, 0.6))
    add('nyc3', src=N_ + 'IMG_3418.MOV', t0=2.0, t1=3.4, vol=M, z=(1.05, 1.05), c=(0.3, 0.5), c2=(0.7, 0.5))
    add('prog', src=N_ + 'chanhee.MOV', t0=0.3, t1=1.5, vol=M, z=(1.0, 1.2), c=(0.5, 0.55))
    add('recital', src=N_ + 'chanhee2.MOV', t0=60.0, t1=62.4, vol=M, z=(1.6, 2.0), c=(0.4, 0.78))
    add('train', src=N_ + 'IMG_4686.MOV', t0=1.0, t1=3.6, vol=M, z=(1.05, 1.15), c=(0.5, 0.5), c2=(0.6, 0.5))
    add('setting', src=S + 'IMG_3427.MOV', t0=1.0, t1=4.2, vol=M, z=(1.0, 1.15), c=(0.3, 0.6), c2=(0.6, 0.6))
    add('nuna', src=S + 'IMG_3428.MOV', t0=3.95, t1=5.25, z=(1.2, 1.35), c=(0.4, 0.5))
    add('fast', src=S + 'IMG_3428.MOV', t0=121.0, t1=122.55, z=(1.2, 1.35), c=(0.4, 0.5))
    add('hooju', src=S + 'IMG_3428.MOV', t0=417.0, t1=418.2, z=(1.2, 1.35), c=(0.4, 0.5))
    add('joy', src=S + 'IMG_3428.MOV', t0=262.85, t1=266.0, z=(1.05, 1.5), c=(0.3, 0.35))
    add('piano', src=S + 'IMG_3440.MOV', t0=100.0, t1=130.0, vol=M, spd=15.0, z=(1.0, 1.15))
    add('stage', src=S + 'IMG_3438.MOV', t0=3.0, t1=4.2, vol=M, z=(1.2, 1.0))
    add('suit', src=S + 'IMG_5420.MOV', t0=8.0, t1=10.4, vol=M, z=(1.0, 1.3), c=(0.5, 0.4))
    add('teaser', src=S + 'IMG_8590.MOV', t0=5.0, t1=6.0, vol=M, z=(1.15, 1.25))
    add('aud', src=S + 'IMG_8602.MOV', t0=1.0, t1=3.5, vol=M, z=(1.0, 1.12), c=(0.5, 0.9), c2=(0.5, 0.9))
    e = [0]
    for c in C: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    E = lambda k, end=False: e[I[k] + (1 if end else 0)]
    NV = '/tmp/claude-0/s/967157151719/scratchpad/gw/nar3d/'
    G = [('vio1', 0.05), ('vio2', 0.1), ('cello', 0.95), ('nyc1', 0.1), ('prog', 0.1), ('train', 0.1), ('setting', 0.1), ('piano', 0.1), ('suit', 0.1)]
    LEN = [1.95, 3.67, 2.43, 3.10, 2.07, 2.12, 2.95, 1.88, 1.75]
    TXT = ['새벽 4시에 잠든 트리오.', '리허설은 오전 10시 반이었는데…', '결국 12시에 허겁지겁 시작.', '오후, 첼리스트 은애는 맨해튼에서.',
           '찬희는 줄리어드 솔로 리사이틀.', '끝나자마자 기차로 공연장까지.', '4시 반, 공연장은 세팅과 리허설 중.', '저녁, 무대가 채워진다.', '그리고, 정장을 입는다.']
    st = [E(k) + d for k, d in G]
    narpos = [(NV + f'L{k}.wav', st[k]) for k in range(len(G))]
    T = [dict(png=text_png('e3q_tease', ['"지금 시간이 몇 시지?"'], 1250, size=96, color=YEL), a=0.0, b=E('rw'), fi=0.01, fo=0.01),
         dict(png=text_png('e3q_rw', ['◀◀  그날 아침'], 760, size=84, font=FM, stroke=6), a=E('rw'), b=E('vio1'), fi=0.01, fo=0.01),
         dict(png=text_png('e3q_hook', ['공연 당일,', ('멤버들은 다 모일 수 있을까?', YEL)], 380, size=72), a=E('vio1'), b=E('vio2'), fi=0.1, fo=0.08),
         dict(png=label('e3q', 3), a=E('vio1'), b=E('teaser'), fi=0.1, fo=0.01)]
    for k in range(len(G)):
        T.append(dict(png=nar(f'e3q_n{k}', [TXT[k]], y=1250), a=st[k], b=min(st[k] + LEN[k] + 0.25, st[k + 1] if k + 1 < len(G) else tot)))
    LIVE = [('nuna', 0.0, 1.3, '"누나 먼저 하라고"', YEL), ('fast', 0.0, 1.55, '"조금 더 빨리?"', YEL), ('hooju', 0.0, 1.2, '"후주가 언제 나와요?"', YEL),
            ('joy', 0.1, 1.8, '"지혜에게 성탄이란?"', None), ('joy', 1.8, 3.15, '"기쁨"', YEL)]
    for k, (ck, a0, b0, t, col) in enumerate(LIVE):
        sz = 120 if t == '"기쁨"' else 84
        T.append(dict(png=text_png(f'e3q_l{k}', [t], 1250, size=sz, **({'color': col} if col else {})), a=E(ck) + a0, b=min(E(ck) + b0, E(ck, True)), fi=0.03, fo=0.03))
    # 시간 진행 바: 0=낮 12시, 1=오후 3시, 2=4시 반, 3=8시 공연
    TS = ['낮 12시', '오후 3시', '4시 반', '8시 공연']
    BAR = [('vio2', 'nyc1', 0.0, 0.2), ('nyc1', 'prog', 0.95, 0.95), ('prog', 'train', 1.25, 1.25), ('train', 'setting', 1.95, 1.95),
           ('setting', 'piano', 2.0, 2.0), ('piano', 'suit', 2.78, 2.78), ('suit', 'teaser', 2.92, 2.92)]
    for k, (k0, k1, p0, p1) in enumerate(BAR):
        a, b = E(k0), E(k1)
        if p0 == p1:
            T.append(dict(png=route_png(f'e3q_b{k}', p0, stops=TS), a=a, b=b, fi=0.12 if k == 0 else 0.0, fo=0.1 if k == len(BAR) - 1 else 0.0))
        else:
            n = 6
            for q in range(n):
                T.append(dict(png=route_png(f'e3q_b{k}_{q}', p0 + (p1 - p0) * q / (n - 1), stops=TS), a=a + (b - a) * q / n, b=a + (b - a) * (q + 1) / n, fi=0.12 if (k == 0 and q == 0) else 0.0, fo=0.0))
    T += [dict(png=text_png('e3q_pop', ['12:00'], 700, size=150, color=YEL), a=E('cello') + 0.15, b=E('nyc1'), fi=0.04),
          dict(png=text_png('e3q_chaos', [('리허설 대혼란', YEL)], 700, size=110), a=E('nuna'), b=E('nuna') + 0.9, fi=0.04, fo=0.08),
          dict(png=text_png('e3q_ff', ['▶▶ x15'], 760, size=70, font=FM, stroke=6), a=E('piano'), b=E('stage'), fi=0.03),
          dict(png=text_png('e3q_all', [('전원 집합', YEL)], 700, size=120), a=E('suit') + 0.3, b=E('teaser'), fi=0.05),
          dict(png=text_png('e3q_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 2.5, b=tot)]
    render('20261216_메누하_귀갓길 3편_v15_음악', C, T,
           bgm=dict(src=BGM22, ss=58.0, start=E('vio1') - 0.05, vol=0.5, voice=1.0, mute=(E('nuna') - 0.2, E('piano') - 0.1)))
    mix_narration(OUT + '20261216_메누하_귀갓길 3편_v15_음악.mp4', narpos, OUT + '20261216_메누하_귀갓길 3편_v15_완성.mp4')
    print('tot', round(tot, 2), {k: round(e[v], 2) for k, v in I.items()})


def ep3_v14():
    """3편 v14(12/16): 대표 "스토리텔링 약함, 신실·지혜 루즈" → 이야기 축 '흩어진 멤버, 공연(8시 무렵)까지 모일 수 있을까':
    장면마다 '공연까지 약 N시간' 카운트다운, 찬희 줄리어드 리사이틀 실제 영상 2개(프로그램·무대), 리허설 현장 목소리 3컷을 1초대로, 기쁨, 전원 집합."""
    M = 0.0
    S, N_ = G3, G3N
    C = []; I = {}
    def add(key, **kw): I[key] = len(C); C.append(kw)
    add('tease', src=S + 'IMG_3428.MOV', t0=22.2, t1=23.45, z=(1.3, 1.55), c=(0.15, 0.85))
    add('rw', src=S + 'IMG_3428.MOV', t0=8.0, t1=20.0, vol=M, rev=12.0, sfx=SC + 'sfx/rewind.wav', z=(1.3, 1.3), c=(0.15, 0.85))
    add('vio1', src=S + 'IMG_3416.MOV', t0=0.3, t1=1.4, vol=M, z=(1.0, 1.3), c=(0.45, 0.3))
    add('score', src=S + 'IMG_3417.MOV', t0=1.0, t1=2.0, vol=M, z=(1.0, 1.35), c=(0.5, 0.4))
    add('vio2', src=S + 'IMG_3416.MOV', t0=2.0, t1=4.9, vol=M, z=(1.35, 1.15), c=(0.2, 0.3), c2=(0.7, 0.4))
    add('cello', src=S + 'IMG_3417.MOV', t0=12.2, t1=15.8, vol=M, z=(1.0, 1.3), c=(0.5, 0.25))
    add('nyc1', src=N_ + 'IMG_3410.MOV', t0=3.0, t1=4.4, vol=M, z=(1.0, 1.1), c=(0.5, 0.5), c2=(0.5, 0.35))
    add('nyc2', src=N_ + 'IMG_3415.MOV', t0=0.8, t1=2.4, vol=M, z=(1.0, 1.12), c=(0.5, 0.6))
    add('nyc3', src=N_ + 'IMG_3418.MOV', t0=2.0, t1=3.4, vol=M, z=(1.05, 1.05), c=(0.3, 0.5), c2=(0.7, 0.5))
    add('prog', src=N_ + 'chanhee.MOV', t0=0.3, t1=1.5, vol=M, z=(1.0, 1.2), c=(0.5, 0.55))
    add('recital', src=N_ + 'chanhee2.MOV', t0=60.0, t1=62.4, vol=M, z=(1.6, 2.0), c=(0.4, 0.78))
    add('train', src=N_ + 'IMG_4686.MOV', t0=1.0, t1=3.6, vol=M, z=(1.05, 1.15), c=(0.5, 0.5), c2=(0.6, 0.5))
    add('setting', src=S + 'IMG_3427.MOV', t0=1.0, t1=4.2, vol=M, z=(1.0, 1.15), c=(0.3, 0.6), c2=(0.6, 0.6))
    add('nuna', src=S + 'IMG_3428.MOV', t0=3.95, t1=5.25, z=(1.2, 1.35), c=(0.4, 0.5))
    add('fast', src=S + 'IMG_3428.MOV', t0=121.0, t1=122.55, z=(1.2, 1.35), c=(0.4, 0.5))
    add('hooju', src=S + 'IMG_3428.MOV', t0=417.0, t1=418.2, z=(1.2, 1.35), c=(0.4, 0.5))
    add('joy', src=S + 'IMG_3428.MOV', t0=262.85, t1=266.0, z=(1.05, 1.5), c=(0.3, 0.35))
    add('piano', src=S + 'IMG_3440.MOV', t0=100.0, t1=130.0, vol=M, spd=15.0, z=(1.0, 1.15))
    add('stage', src=S + 'IMG_3438.MOV', t0=3.0, t1=4.2, vol=M, z=(1.2, 1.0))
    add('suit', src=S + 'IMG_5420.MOV', t0=8.0, t1=10.4, vol=M, z=(1.0, 1.3), c=(0.5, 0.4))
    add('teaser', src=S + 'IMG_8590.MOV', t0=5.0, t1=6.0, vol=M, z=(1.15, 1.25))
    add('aud', src=S + 'IMG_8602.MOV', t0=1.0, t1=3.5, vol=M, z=(1.0, 1.12), c=(0.5, 0.9), c2=(0.5, 0.9))
    e = [0]
    for c in C: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    E = lambda k, end=False: e[I[k] + (1 if end else 0)]
    NV = '/tmp/claude-0/s/967157151719/scratchpad/gw/nar3d/'
    G = [('vio1', 0.05), ('vio2', 0.1), ('cello', 0.95), ('nyc1', 0.1), ('prog', 0.1), ('train', 0.1), ('setting', 0.1), ('piano', 0.1), ('suit', 0.1)]
    LEN = [1.95, 3.67, 2.43, 3.10, 2.07, 2.12, 2.95, 1.88, 1.75]
    TXT = ['새벽 4시에 잠든 트리오.', '리허설은 오전 10시 반이었는데…', '결국 12시에 허겁지겁 시작.', '오후, 첼리스트 은애는 맨해튼에서.',
           '찬희는 줄리어드 솔로 리사이틀.', '끝나자마자 기차로 공연장까지.', '4시 반, 공연장은 세팅과 리허설 중.', '저녁, 무대가 채워진다.', '그리고, 정장을 입는다.']
    st = [E(k) + d for k, d in G]
    narpos = [(NV + f'L{k}.wav', st[k]) for k in range(len(G))]
    T = [dict(png=text_png('e3p_tease', ['"지금 시간이 몇 시지?"'], 1250, size=96, color=YEL), a=0.0, b=E('rw'), fi=0.01, fo=0.01),
         dict(png=text_png('e3p_rw', ['◀◀  그날 아침'], 760, size=84, font=FM, stroke=6), a=E('rw'), b=E('vio1'), fi=0.01, fo=0.01),
         dict(png=text_png('e3p_hook', ['공연 당일,', ('멤버들은 다 모일 수 있을까?', YEL)], 380, size=72), a=E('vio1'), b=E('vio2'), fi=0.1, fo=0.08),
         dict(png=label('e3p', 3), a=E('vio1'), b=E('teaser'), fi=0.1, fo=0.01)]
    for k in range(len(G)):
        T.append(dict(png=nar(f'e3p_n{k}', [TXT[k]], y=1250), a=st[k], b=min(st[k] + LEN[k] + 0.25, st[k + 1] if k + 1 < len(G) else tot)))
    LIVE = [('nuna', 0.0, 1.3, '"누나 먼저 하라고"', YEL), ('fast', 0.0, 1.55, '"조금 더 빨리?"', YEL), ('hooju', 0.0, 1.2, '"후주가 언제 나와요?"', YEL),
            ('joy', 0.1, 1.8, '"지혜에게 성탄이란?"', None), ('joy', 1.8, 3.15, '"기쁨"', YEL)]
    for k, (ck, a0, b0, t, col) in enumerate(LIVE):
        sz = 120 if t == '"기쁨"' else 84
        T.append(dict(png=text_png(f'e3p_l{k}', [t], 1250, size=sz, **({'color': col} if col else {})), a=E(ck) + a0, b=min(E(ck) + b0, E(ck, True)), fi=0.03, fo=0.03))
    # 장소 + 남은 시간(공연 8시 무렵 기준)
    SP = [('vio2', 'cello', True, '낮 12:39 · 트리오 · 집', '공연까지 약 7시간'),
          ('nyc1', 'prog', False, '오후 2:55 · 은애 · 맨해튼', '공연까지 약 5시간'),
          ('prog', 'train', False, '오후 3:40 · 찬희 · 줄리어드', '공연까지 약 4시간'),
          ('train', 'setting', False, '오후 4:23 · 찬희 · 기차', '공연까지 약 3시간 반'),
          ('setting', 'joy', True, '오후 4:25 · 공연장', '공연까지 약 3시간 반'),
          ('piano', 'suit', False, '저녁 7:13 · 공연장', '공연까지 약 45분'),
          ('suit', 'teaser', False, '저녁 7:43 · 대기실', '공연까지 약 15분')]
    for k, (k0, k1, last_end, t1, t2) in enumerate(SP):
        a = E(k0); b = E(k1, True) if last_end else E(k1)
        T.append(dict(png=stamp_png(f'e3p_s{k}', t1), a=a, b=b))
        T.append(dict(png=text_png(f'e3p_c{k}', [(t2, YEL)], 400, size=58, font=FM, stroke=5), a=a, b=b, fi=0.08, fo=0.05))
    T += [dict(png=text_png('e3p_pop', ['12:00'], 700, size=150, color=YEL), a=E('cello') + 0.15, b=E('nyc1'), fi=0.04),
          dict(png=text_png('e3p_chaos', [('리허설 대혼란', YEL)], 700, size=110), a=E('nuna'), b=E('nuna') + 0.9, fi=0.04, fo=0.08),
          dict(png=text_png('e3p_ff', ['▶▶ x15'], 760, size=70, font=FM, stroke=6), a=E('piano'), b=E('stage'), fi=0.03),
          dict(png=text_png('e3p_all', [('전원 집합', YEL)], 700, size=120), a=E('suit') + 0.3, b=E('teaser'), fi=0.05),
          dict(png=stamp_png('e3p_night', '그날 밤'), a=E('teaser'), b=tot),
          dict(png=text_png('e3p_end', ['4편: 공연', '팔로우하고 이어보기'], 1200, size=60, font=FM, stroke=5), a=tot - 2.5, b=tot)]
    render('20261216_메누하_귀갓길 3편_v14_음악', C, T,
           bgm=dict(src=BGM22, ss=58.0, start=E('vio1') - 0.05, vol=0.5, voice=1.0, mute=(E('nuna') - 0.2, E('piano') - 0.1)))
    mix_narration(OUT + '20261216_메누하_귀갓길 3편_v14_음악.mp4', narpos, OUT + '20261216_메누하_귀갓길 3편_v14_완성.mp4')
    print('tot', round(tot, 2), {k: round(e[v], 2) for k, v in I.items()})


def ep4_v1():
    """4편 v1(12/16): 회사 결정안. 20초 안팎, 앞 편 몰라도 이해되게 + 12/20 로즐린 공연 홍보 겸용.
    0-3초 귀갓길 3장면 몽타주(기차 없음 → 새벽 짐 → 줄리어드) → 가득 찬 객석 → 배우 노래(현장 소리) → 트리오 → 끝: 귀갓길 끝·1편부터 보기 + 12/20."""
    M = 0.0
    S, N_ = G3, G3N
    C = []; I = {}
    def add(key, **kw): I[key] = len(C); C.append(kw)
    add('m1', src=RAW + 'IMG_5400.MOV', t0=1.2, t1=2.2, vol=M, z=(1.0, 1.25), c=(0.45, 0.3))
    add('m2', src=RAW + 'IMG_5401.MOV', t0=0.4, t1=1.4, vol=M, z=(1.05, 1.2), c=(0.5, 0.45))
    add('m3', src=N_ + 'chanhee2.MOV', t0=60.0, t1=61.0, vol=M, z=(1.6, 1.9), c=(0.4, 0.78))
    add('aud1', src=S + 'IMG_8597.MOV', t0=1.0, t1=3.0, vol=M, z=(1.0, 1.1), c=(0.5, 0.6))
    add('aud2', src=S + 'IMG_8602.MOV', t0=1.0, t1=2.2, vol=M, z=(1.1, 1.15), c=(0.4, 0.75), c2=(0.6, 0.75))
    add('song', src=S + 'IMG_8591.MOV', t0=8.0, t1=13.5, z=(1.25, 1.45), c=(0.5, 0.45))
    add('trio', src=S + 'IMG_8596.MOV', t0=2.0, t1=5.3, vol=M, z=(1.5, 1.7), c=(0.5, 0.7))
    add('end', src=S + 'IMG_8599.MOV', t0=1.0, t1=4.0, vol=M, z=(1.0, 1.08), c=(0.5, 0.7))
    e = [0]
    for c in C: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    E = lambda k, end=False: e[I[k] + (1 if end else 0)]
    T = [dict(png=label('e4a', 4), a=0.0, b=tot - 2.5, fi=0.05, fo=0.05),
         dict(png=text_png('e4a_c1', [('기차 없음', YEL)], 700, size=110), a=E('m1') + 0.05, b=E('m2'), fi=0.02, fo=0.02),
         dict(png=text_png('e4a_c2', [('새벽 짐 끌기', YEL)], 700, size=110), a=E('m2'), b=E('m3'), fi=0.02, fo=0.02),
         dict(png=text_png('e4a_c3', [('공연 3시간 전', YEL)], 700, size=110), a=E('m3'), b=E('aud1'), fi=0.02, fo=0.02),
         dict(png=nar('e4a_n1', ['기차 놓치고, 새벽 4시에 자고, 그날 밤.']), a=0.1, b=E('aud1')),
         dict(png=stamp_png('e4a_night', '그날 밤 · 공연장'), a=E('aud1'), b=E('song')),
         dict(png=nar('e4a_n2', ['예배당이 가득 찼다.']), a=E('aud1') + 0.1, b=E('song')),
         dict(png=nar('e4a_n3', ['기차는 놓쳤지만, 무대는 놓치지 않았다.']), a=E('trio') + 0.1, b=E('end')),
         dict(png=nar('e4a_n4', ['메누하의 귀갓길, 끝.']), a=E('end') + 0.1, b=tot - 2.4),
         dict(png=text_png('e4a_end', ['귀갓길 끝 · 1편부터 보기', ('12.20(일) 6:30 로즐린한인교회', YEL), '다음 무대에서 만나요'], 1150, size=58, font=FM, stroke=5), a=tot - 2.4, b=tot)]
    render('20261216_메누하_귀갓길 4편_v1_음악', C, T,
           bgm=dict(src=BGM22, ss=58.0, start=0.0, vol=0.5, voice=1.0, mute=(E('song') - 0.15, E('trio'))))
    print('tot', round(tot, 2), {k: round(e[v], 2) for k, v in I.items()})


def ep4_v2():
    """4편 v2(12/16): 대표 나레이션 녹음(nar4) 반영, 훅 컷 1.4초씩, 끝 장면 4초. 이하 v1: 회사 결정안. 20초 안팎, 앞 편 몰라도 이해되게 + 12/20 로즐린 공연 홍보 겸용.
    0-3초 귀갓길 3장면 몽타주(기차 없음 → 새벽 짐 → 줄리어드) → 가득 찬 객석 → 배우 노래(현장 소리) → 트리오 → 끝: 귀갓길 끝·1편부터 보기 + 12/20."""
    M = 0.0
    S, N_ = G3, G3N
    C = []; I = {}
    def add(key, **kw): I[key] = len(C); C.append(kw)
    add('m1', src=RAW + 'IMG_5400.MOV', t0=1.0, t1=2.4, vol=M, z=(1.0, 1.25), c=(0.45, 0.3))
    add('m2', src=RAW + 'IMG_5401.MOV', t0=0.3, t1=1.7, vol=M, z=(1.05, 1.2), c=(0.5, 0.45))
    add('m3', src=N_ + 'chanhee2.MOV', t0=60.0, t1=61.4, vol=M, z=(1.6, 1.9), c=(0.4, 0.78))
    add('aud1', src=S + 'IMG_8597.MOV', t0=1.0, t1=3.0, vol=M, z=(1.0, 1.1), c=(0.5, 0.6))
    add('aud2', src=S + 'IMG_8602.MOV', t0=1.0, t1=2.2, vol=M, z=(1.1, 1.15), c=(0.4, 0.75), c2=(0.6, 0.75))
    add('song', src=S + 'IMG_8591.MOV', t0=8.0, t1=13.5, z=(1.25, 1.45), c=(0.5, 0.45))
    add('trio', src=S + 'IMG_8596.MOV', t0=2.0, t1=5.3, vol=M, z=(1.5, 1.7), c=(0.5, 0.7))
    add('end', src=S + 'IMG_8599.MOV', t0=1.0, t1=5.0, vol=M, z=(1.0, 1.08), c=(0.5, 0.7))
    e = [0]
    for c in C: e.append(e[-1] + (c['t1'] - c['t0']) / c.get('rev', c.get('spd', 1)))
    tot = e[-1]
    E = lambda k, end=False: e[I[k] + (1 if end else 0)]
    T = [dict(png=label('e4b', 4), a=0.0, b=E('end') + 1.8, fi=0.05, fo=0.05),
         dict(png=text_png('e4b_c1', [('기차 없음', YEL)], 700, size=110), a=E('m1') + 0.05, b=E('m2'), fi=0.02, fo=0.02),
         dict(png=text_png('e4b_c2', [('새벽 짐 끌기', YEL)], 700, size=110), a=E('m2'), b=E('m3'), fi=0.02, fo=0.02),
         dict(png=text_png('e4b_c3', [('공연 3시간 전', YEL)], 700, size=110), a=E('m3'), b=E('aud1'), fi=0.02, fo=0.02),
         dict(png=nar('e4b_n1', ['기차 놓치고, 새벽 4시에 자고, 그날 밤.']), a=0.1, b=E('aud1')),
         dict(png=stamp_png('e4b_night', '그날 밤 · 공연장'), a=E('aud1'), b=E('song')),
         dict(png=nar('e4b_n2', ['예배당이 가득 찼다.']), a=E('aud1') + 0.1, b=E('song')),
         dict(png=nar('e4b_n3', ['기차는 놓쳤지만, 무대는 놓치지 않았다.']), a=E('trio') + 0.1, b=E('end')),
         dict(png=nar('e4b_n4', ['메누하의 귀갓길, 끝.']), a=E('end') + 0.1, b=E('end') + 1.95),
         dict(png=text_png('e4b_end', ['귀갓길 끝 · 1편부터 보기', ('12.20(일) 6:30 로즐린한인교회', YEL), '다음 무대에서 만나요'], 1150, size=58, font=FM, stroke=5), a=E('end') + 1.8, b=tot)]
    NA = '/tmp/claude-0/s/967157151719/scratchpad/gw/nar4/'
    narpos = [(NA + 'A.wav', 0.05), (NA + 'B.wav', E('aud1') + 0.1), (NA + 'C.wav', E('trio') + 0.1), (NA + 'D.wav', E('end') + 0.1)]
    render('20261216_메누하_귀갓길 4편_v2_음악', C, T,
           bgm=dict(src=BGM22, ss=58.0, start=0.0, vol=0.5, voice=1.0, mute=(E('song') - 0.15, E('trio'))))
    mix_narration(OUT + '20261216_메누하_귀갓길 4편_v2_음악.mp4', narpos, OUT + '20261216_메누하_귀갓길 4편_v2_완성.mp4')
    print('tot', round(tot, 2), {k: round(e[v], 2) for k, v in I.items()})


if __name__ == '__main__':
    globals()[sys.argv[1]]()
