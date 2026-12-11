"""B 릴스 훅 (20~30초): 0초 연주 클라이맥스(싱크) → 0.75배 브이로그 몽타주(오디오는 계속) → 싱크 연주 → 공연 정보 엔드카드.
첫 사용: 2026-12-11 메누하 12/12 충신교회 「낯선 땅, 거룩한 밤」 D-1 릴스 (12/10 2차 리허설 원본).
재사용: SRC/RAW/A0/SH/CAPS/LABEL/END_CARD만 바꾼다. 실행: python3 -I hook_reel.py 0.5 (미리보기) / 1 (1080)."""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cinelib
from cinelib import *

SC = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
OW, OH = int(W*SC)//2*2, int(H*SC)//2*2
SW, SHH = OW, int(1190*SC)//2*2          # shot size: picture 1110 + 80 so finish_chain's crop lands at y=0
S = '/tmp/claude-0/s/967157151719/scratchpad/o1212/src/'
WD = '/tmp/claude-0/s/967157151719/scratchpad/o1212/work/'; os.makedirs(WD, exist_ok=True)
RAW = S + 'IMG_5363.MOV'   # 37분 리허설 전체 (세로 4K)
A0 = 282.0                 # 오디오 시작 = 가장 센 소리 (4:42)
END = 32.0
TAG = 'v3'

# crop boxes on the portrait frame (4K: 2160x3840, 1080p: 1080x1920), aspect 1080:1190
def box(x, y, w): h = int(w*1190/1080)//2*2; return f'crop={w}:{h}:{x}:{y}'
WIDE  = box(260, 880, 1720)
VIOL  = box(230, 1230, 900)
CELLO = box(1050, 1290, 900)
ACT   = box(120, 60, 1200)      # 대사 장면 (12/10 리허설 20:36~20:52, 옆모습)
PIANO = box(0, 1250, 1500)      # IMG_3375 피아노 파트 (피아노·첼로)
FULLV = lambda y: box(0, y, 2160)
FULL1080 = lambda y: box(0, y, 1080)
# 컷 1.6~2.4초. 훅 → 가는 길(기차·역·거리·커피) → 도착(본당, 단원들) → 긴장(큐시트·악보·대사) → 해소(연주) → 안내 → 루프
# (out_start, out_end, src, src_start or None=synced, crop, grade, slow, transition, xdur)
X = 0.2
SH = [(0.0,  2.4, RAW,              None, VIOL,  M, 1,    'fade', X),
      (2.4,  4.4, S+'IMG_3260.MOV', 2.0,  FULLV(700),  M, 1, 'fade', X),
      (4.4,  6.2, S+'IMG_3367.MOV', 8.6,  FULLV(1300), M, 1, 'fade', X),
      (6.2,  8.4, S+'IMG_3324.MOV', 3.0,  FULL1080(500), M, 0.8, 'fade', X),
      (8.4, 10.6, S+'IMG_5361.MOV', 7.0,  FULLV(760),  M, 0.8, 'fade', X),
      (10.6,13.0, S+'IMG_3377.MOV', 1.6,  FULLV(1100), M, 0.8, 'fadeblack', 0.4),
      (13.0,14.8, S+'IMG_3322.MOV', 1.0,  FULL1080(400), M, 1, 'fade', X),
      (14.8,16.4, S+'IMG_3374.MOV', 3.0,  FULLV(1000), M, 1, 'fade', X),
      (16.4,18.6, RAW,              1236, ACT,   M, 1,    'fade', X),
      (18.6,21.0, RAW,              None, CELLO, M, 1,    'fade', X),
      (21.0,23.0, S+'IMG_3375.MOV', 12.0, PIANO, M, 1,    'fade', X),
      (23.0,25.2, RAW,              None, WIDE,  M, 1,    'fade', X),
      (25.2,27.4, RAW,              None, VIOL,  M, 1,    'fade', X),
      (27.4,END,  RAW,              None, WIDE,  M, 1,    None,  0)]

def label():
    im = Image.new('RGBA', (W, H), (0,0,0,0)); d = ImageDraw.Draw(im)
    spaced(d, W/2, 258, 'MENUHA ENSEMBLE', F('cormorant-garamond-v21-latin-500.ttf', 34), (226,220,208), 10)
    spaced(d, W/2, 300, 'DEC 12, 2026  ·  FLUSHING, NEW YORK', F('cormorant-garamond-v21-latin-500.ttf', 25), (200,170,112), 4)
    # 메누하 뉴욕 요소: 하단 띠 위쪽에 뉴욕 라인 드로잉을 좌우 끝까지 (사진 아래 경계에 걸침)
    from skyline import ny
    sk = Image.new('RGBA', (W, H), (0,0,0,0))
    ny(sk, 0, 1452, 540, (236,230,218,235), (203,181,148,255), lw=2.4)
    ny(sk, 540, 1452, 540, (236,230,218,235), (203,181,148,255), lw=2.4)
    im.alpha_composite(sk)
    return im
cinelib.label = label

def end_card():
    im = Image.new('RGBA', (W, H), (8,8,10,215)); d = ImageDraw.Draw(im)
    spaced(d, W/2, 700, '오늘 저녁', F(KR, 34), GOLD2, 8)
    spaced(d, W/2, 790, '낯선 땅, 거룩한 밤', F('noto-serif-kr-v32-korean_latin-500.ttf', 58), IV, 6)
    d.text((W/2, 870), 'A Strange Land, A Holy Night', font=F(CG_IT, 44), fill=GOLD2, anchor='mm')
    d.line((W/2-40, 940, W/2+40, 940), fill=GOLD, width=2)
    spaced(d, W/2, 1010, '12.12 SAT  ·  7:30 PM', F(CG, 40), IV, 6)
    spaced(d, W/2, 1075, '뉴욕충신교회', F(KR, 34), IV, 4)
    d.text((W/2, 1128), 'Choongsyn Korean Church  ·  Flushing', font=F(CG_IT, 34), fill=IV, anchor='mm')
    spaced(d, W/2, 1190, '음악 + 연극  ·  입장 무료', F(KR, 30), GOLD2, 3)
    return im

CAPS = [(2.6, 10.4, cap('공연 이틀 전, 리허설 가는 길', 'On the way to rehearsal')),
        (13.2, 18.4, cap('음악에, 이번엔 연극까지', 'Music, and this time, theatre')),
        (27.9, END, end_card())]

ins, fl = [], []
for i, (a, b, src, ss, crop, g, slow, tr, x) in enumerate(SH):
    L = b - a + x; o = WD + f'{TAG}shot{i}.mp4'
    if ss is None:
        vf = f"fps=24,{crop},scale={SW}:{SHH}:flags=lanczos,setsar=1,{g},format=yuv420p"
        cmd = ['ffmpeg','-v','error','-ss',f'{A0+a:.3f}','-t',f'{L:.3f}','-i',src,'-vf',vf]
    else:
        vf = f"setpts=(PTS-STARTPTS)/{slow},fps=24,{crop},scale={SW}:{SHH}:flags=lanczos,setsar=1,{g},format=yuv420p"
        cmd = ['ffmpeg','-v','error','-ss',str(ss),'-t',f'{L*slow+0.3:.3f}','-i',src,'-vf',vf,'-t',f'{L:.3f}']
        if slow == 1: cmd[cmd.index('-vf')+1] = vf.replace('setpts=(PTS-STARTPTS)/1,', '')
    subprocess.run(cmd + ['-an','-c:v','libx264','-preset','veryfast','-crf','16','-y',o], check=True)
    ins += ['-i', o]; fl.append(f"[{i}:v]setpts=PTS-STARTPTS[k{i}]")
NS = len(SH); ins += ['-ss', str(A0), '-t', str(END), '-i', RAW]
lv = 'k0'
for i in range(1, NS):
    tr, x = SH[i-1][7], SH[i-1][8]
    fl.append(f"[{lv}][k{i}]xfade=transition={tr}:duration={x}:offset={SH[i][0]}[x{i}]"); lv = f'x{i}'
fl.append(f"[{lv}]{finish_chain(SC, OW, OH)}[v0]")
last = overlay_caps(ins, fl, 'v0', CAPS, END, OW, OH, WD, NS+1)
fl.append(f"[{last}]fade=t=out:st={END-0.6}:d=0.6[vout]")
fl.append(f"[{NS}:a]asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.05,afade=t=out:st={END-2.2}:d=2.2,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
out = WD + f'hook{TAG}_{"preview" if SC < 1 else "1080"}.mp4'
encode(ins, fl, '[vout]', '[aout]', out, END, SC)
