"""D 리허설 브이로그 릴스 (30~40초, 9:16 풀화면): 시간 순서 + 현장 소리 + 시각 스탬프 + 마지막에 클라이맥스로 기대감.
대표 피드백 2026-12-11: "이런 느낌(시네마틱 트레일러) 말고, 브이로그처럼 시간 순서대로, 재밌게. 기대감을 가질 수 있게."
구조: 0초 클라이맥스 1.8초 맛보기 → 시간 순서 브이로그(각 컷 현장 소리 + 은은한 연주 깔기) → 리허설 연주가 커짐
      → 리허설 끝·귀가 → 다시 클라이맥스 → '나머지는 공연장에서' 안내 화면.
재사용: SH(컷 목록)와 end_card만 바꾼다. 실행: python3 -I vlog_reel.py 0.5 / 1"""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cinelib import F, CG, CG_IT, KR, IV, GOLD, GOLD2, Image, ImageDraw, spaced, M
from PIL import ImageFilter

SC = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
W, H = 1080, 1920
OW, OH = int(W*SC)//2*2, int(H*SC)//2*2
S = '/tmp/claude-0/s/967157151719/scratchpad/o1212/src/'
WD = '/tmp/claude-0/s/967157151719/scratchpad/o1212/work/vlog/'; os.makedirs(WD, exist_ok=True)
RAW = S + 'IMG_5363.MOV'
KR5 = 'noto-serif-kr-v32-korean_latin-500.ttf'

def box(x, y, w): h = int(w*16/9)//2*2; return f'crop={w}:{h}:{x}:{y}'
FULL4K, FULLHD = box(0, 0, 2160), box(0, 0, 1080)
VIOL, CELLO, WIDE = box(150, 860, 1000), box(1000, 940, 1000), box(230, 640, 1720)
ACT = box(0, 0, 1215)
PIANO = box(0, 900, 1600)

# (dur, src, ss, crop, slow, own-audio gain, bed gain, stamp, caption ko, caption en)
SH = [
 (1.8, RAW, 282.0, VIOL, 1, 1.0, 0, '', '', ''),                                       # 맛보기: 가장 센 소리
 (2.2, S+'IMG_3260.MOV', 1.5, FULL4K, 1, 0.5, 0.35, '12.9  ·  1:32 AM', 'D-3, 새벽 1시 반. 체력 충전 중', 'Charging up'),
 (1.8, S+'IMG_3367.MOV', 8.4, FULL4K, 1, 0.6, 0.35, '12.10  ·  1:25 PM', '리허설 가는 날', 'Rehearsal day'),
 (1.6, S+'IMG_5360.MOV', 11.6, FULL4K, 1, 0.6, 0.35, '1:47 PM', '일단 크로플부터', 'Croffle first'),
 (1.8, S+'IMG_3374.MOV', 2.6, FULL4K, 1, 0.6, 0.35, '1:50 PM', '커피 마시며 악보 한 번 더', 'One more look at the score'),
 (1.8, S+'IMG_5361.MOV', 7.0, FULL4K, 1, 0.6, 0.35, '1:51 PM', '출발', "Let's go"),
 (1.8, S+'IMG_3322.MOV', 1.0, FULLHD, 1, 0.5, 0.35, '2:43 PM', '도착. 오늘의 순서', 'Arrived. Today\'s run-through'),
 (2.0, S+'IMG_3375.MOV', 12.0, PIANO, 1, 0.6, 0.35, '2:45 PM', '피아노 파트 맞추는 중', 'Piano part'),
 (2.6, RAW, 1236.0, ACT, 1, 1.0, 0.0, '3:34 PM', '이번엔 대사도 합니다 (진짜로요)', 'Yes, we act this time'),
 (2.4, RAW, 268.0, CELLO, 1, 1.0, 0, '', '', ''),                                       # 연주가 들어오는 순간
 (2.4, RAW, 270.4, WIDE, 1, 1.0, 0, '', '', ''),
 (2.2, S+'IMG_3377.MOV', 1.4, FULL4K, 1, 0.7, 0.3, '4:01 PM', '리허설 끝!', 'Rehearsal done'),
 (1.6, S+'IMG_3324.MOV', 3.0, FULLHD, 1, 0.5, 0.3, '4:04 PM', '', ''),
 (2.0, S+'IMG_5364.MOV', 1.8, FULL4K, 1, 0.5, 0.3, '4:28 PM', '집에 가는 길. 이제 진짜 공연만 남았다', 'Now, only the concert is left'),
 (2.2, RAW, 282.0, VIOL, 1, 1.0, 0, '', '', ''),                                       # 다시 클라이맥스
 (5.0, RAW, 284.2, WIDE, 1, 1.0, 0, 'END', '', ''),                                     # 안내 화면 아래
]
BED = (395.0, 0.0)   # 브이로그 구간 아래 은은하게 까는 리허설 연주 (6:35~)
END = sum(s[0] for s in SH)

def shadow_text(im, xy, text, font, fill, anchor, sp=0):
    lay = Image.new('RGBA', im.size, (0,0,0,0)); d = ImageDraw.Draw(lay)
    if sp: spaced(d, xy[0], xy[1], text, font, (0,0,0,170), sp)
    else: d.text(xy, text, font=font, fill=(0,0,0,170), anchor=anchor)
    lay = lay.filter(ImageFilter.GaussianBlur(6)); im.alpha_composite(lay)
    d = ImageDraw.Draw(im)
    if sp: spaced(d, xy[0], xy[1], text, font, fill, sp)
    else: d.text(xy, text, font=font, fill=fill, anchor=anchor)

def overlay(stamp, ko, en):
    im = Image.new('RGBA', (W, H), (0,0,0,0))
    if stamp:
        shadow_text(im, (80, 300), stamp, F(CG_IT, 46), (236,226,206,255), 'lm')
    if ko:
        size = 50
        while ImageDraw.Draw(im).textlength(ko, font=F(KR5, size)) > 760 and size > 34: size -= 1
        shadow_text(im, (W/2, 1430), ko, F(KR5, size), IV+(255,), 'mm')
        if en: shadow_text(im, (W/2, 1500), en, F(CG_IT, 36), GOLD2+(255,), 'mm')
    return im

def end_card():
    im = Image.new('RGBA', (W, H), (8,8,10,200)); d = ImageDraw.Draw(im)
    spaced(d, W/2, 640, '나머지는 공연장에서', F(KR, 40), GOLD2, 6)
    spaced(d, W/2, 760, '낯선 땅, 거룩한 밤', F(KR5, 64), IV, 6)
    d.text((W/2, 845), 'A Strange Land, A Holy Night', font=F(CG_IT, 46), fill=GOLD2, anchor='mm')
    d.line((W/2-40, 915, W/2+40, 915), fill=GOLD, width=2)
    spaced(d, W/2, 985, '오늘 저녁  ·  12.12 SAT  ·  7:30 PM', F(KR, 36), IV, 3)
    spaced(d, W/2, 1050, '뉴욕충신교회', F(KR, 36), IV, 4)
    d.text((W/2, 1105), 'Choongsyn Korean Church  ·  Flushing', font=F(CG_IT, 36), fill=IV, anchor='mm')
    spaced(d, W/2, 1170, '음악 + 연극  ·  입장 무료', F(KR, 32), GOLD2, 3)
    spaced(d, W/2, 1250, 'MENUHA ENSEMBLE', F(CG, 30), IV, 12)
    return im

GRADE = M + ",eq=contrast=1.05:saturation=1.05,vignette=angle=PI/5"
ins, fl, t = [], [], 0.0
for i, (dur, src, ss, crop, slow, ag, bg, stamp, ko, en) in enumerate(SH):
    o = WD + f's{i}.mp4'
    vf = f"fps=30,{crop},scale={OW}:{OH}:flags=lanczos,setsar=1,{GRADE},format=yuv420p"
    af = f"aformat=sample_rates=48000:channel_layouts=stereo,volume={ag},afade=t=in:d=0.04,afade=t=out:st={dur-0.06:.3f}:d=0.06"
    subprocess.run(['ffmpeg','-v','error','-ss',f'{ss:.3f}','-t',f'{dur:.3f}','-i',src,'-vf',vf,'-af',af,'-t',f'{dur:.3f}',
                    '-c:v','libx264','-preset','veryfast','-crf','16','-c:a','pcm_s16le','-y',o.replace('.mp4','.mov')], check=True)
    ins += ['-i', o.replace('.mp4','.mov')]
    pic = WD + f'o{i}.png'
    (end_card() if stamp == 'END' else overlay(stamp, ko, en)).resize((OW, OH), Image.LANCZOS).save(pic)
    ins += ['-loop','1','-framerate','30','-t',f'{dur:.3f}','-i', pic]
    a, b = 2*i, 2*i+1
    fade = "fade=t=in:st=0:d=0.5:alpha=1" if stamp == 'END' else "fade=t=in:st=0:d=0.15:alpha=1"
    fl.append(f"[{b}:v]format=rgba,{fade}[g{i}]")
    fl.append(f"[{a}:v][g{i}]overlay=0:0:shortest=1,setpts=PTS-STARTPTS[v{i}]")
    fl.append(f"[{a}:a]asetpts=PTS-STARTPTS[a{i}]")
    t += dur
n = len(SH)
fl.append(''.join(f'[v{i}][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[vc][ac]')
# 은은한 연주 깔기: 각 컷의 bed gain 에 맞춰 볼륨 자동화
bi = 2*n; ins += ['-ss', f'{BED[0]:.3f}', '-t', f'{END:.3f}', '-i', RAW]
expr, t = [], 0.0
for (dur, *_r) in SH:
    g = _r[5]; expr.append(f"between(t,{t:.3f},{t+dur:.3f})*{g}"); t += dur
fl.append(f"[{bi}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume='{'+'.join(expr)}':eval=frame,lowpass=f=6000[bed]")
fl.append(f"[ac][bed]amix=inputs=2:normalize=0,afade=t=out:st={END-1.5:.3f}:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
fl.append(f"[vc]fade=t=out:st={END-0.4:.3f}:d=0.4[vout]")
out = WD + f'vlog_{"preview" if SC < 1 else "1080"}.mp4'
r = subprocess.run(['ffmpeg','-v','error',*ins,'-filter_complex',';'.join(fl),'-map','[vout]','-map','[aout]',
    '-c:v','libx264','-preset','veryfast' if SC < 1 else 'medium','-crf','23' if SC < 1 else '19','-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','160k','-ar','48000','-t',f'{END:.3f}','-movflags','+faststart','-y',out], capture_output=True, text=True)
print(r.stderr[-2500:] if r.returncode else f'OK {out} {END:.2f}')
