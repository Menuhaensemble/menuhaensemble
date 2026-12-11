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
END = 28.0

# crop boxes on the portrait 2160x3840 frame, aspect 1080:1190
def box(x, y, w): h = int(w*1190/1080)//2*2; return f'crop={w}:{h}:{x}:{y}'
WIDE  = box(260, 1060, 1720)
VIOL  = box(230, 1230, 900)
CELLO = box(1050, 1290, 900)
V5361 = box(0, 760, 2160)
V5364 = box(0, 560, 2160)
# (out_start, out_end, src, src_start or None=synced, crop, grade, slow, transition, xdur)
SH = [(0.0,  3.6, RAW,          None, VIOL,  M, 1,    'fade', 0.5),
      (3.6,  7.2, RAW,          None, CELLO, M, 1,    'fade', 0.8),
      (7.2, 11.2, S+'IMG_5361.MOV', 6.6, V5361, M, 0.75, 'fade', 0.8),
      (11.2,15.4, S+'IMG_5364.MOV', 1.6, V5364, M, 0.8, 'fadeblack', 1.0),
      (15.4,20.0, RAW,          None, WIDE,  M, 1,    'fade', 0.6),
      (20.0,23.6, RAW,          None, VIOL,  M, 1,    'fade', 0.6),
      (23.6,END,  RAW,          None, WIDE,  M, 1,    None,  0)]

def label():
    im = Image.new('RGBA', (W, H), (0,0,0,0)); d = ImageDraw.Draw(im)
    spaced(d, W/2, 258, 'MENUHA ENSEMBLE', F('cormorant-garamond-v21-latin-500.ttf', 34), (226,220,208), 10)
    spaced(d, W/2, 300, 'DEC 12, 2026  ·  FLUSHING, NEW YORK', F('cormorant-garamond-v21-latin-500.ttf', 25), (200,170,112), 4)
    return im
cinelib.label = label

def end_card():
    im = Image.new('RGBA', (W, H), (8,8,10,215)); d = ImageDraw.Draw(im)
    spaced(d, W/2, 700, '내일 저녁', F(KR, 34), GOLD2, 8)
    spaced(d, W/2, 790, '낯선 땅, 거룩한 밤', F('noto-serif-kr-v32-korean_latin-500.ttf', 58), IV, 6)
    d.text((W/2, 870), 'A Strange Land, A Holy Night', font=F(CG_IT, 44), fill=GOLD2, anchor='mm')
    d.line((W/2-40, 940, W/2+40, 940), fill=GOLD, width=2)
    spaced(d, W/2, 1010, '12.12 SAT  ·  7:30 PM', F(CG, 40), IV, 6)
    spaced(d, W/2, 1075, '뉴욕충신교회  ·  Flushing', F(KR, 34), IV, 3)
    spaced(d, W/2, 1135, '음악 + 연극  ·  입장 무료', F(KR, 30), GOLD2, 3)
    return im

CAPS = [(0.6, 6.6,  cap('공연 이틀 전, 교회에서 리허설', 'Two days before the concert')),
        (7.8, 14.8, cap('악기 메고, 커피 한 잔 들고', 'Instruments on our backs, coffee in hand')),
        (16.0, 22.6, cap('이번엔 음악에 연극까지', 'This time, music and theatre')),
        (23.8, END, end_card())]

ins, fl = [], []
for i, (a, b, src, ss, crop, g, slow, tr, x) in enumerate(SH):
    L = b - a + x; o = WD + f'hshot{i}.mp4'
    if ss is None:
        vf = f"fps=24,{crop},scale={SW}:{SHH}:flags=lanczos,setsar=1,{g},format=yuv420p"
        cmd = ['ffmpeg','-v','error','-ss',f'{A0+a:.3f}','-t',f'{L:.3f}','-i',src,'-vf',vf]
    else:
        vf = f"setpts=(PTS-STARTPTS)/{slow},fps=24,{crop},scale={SW}:{SHH}:flags=lanczos,setsar=1,{g},format=yuv420p"
        cmd = ['ffmpeg','-v','error','-ss',str(ss),'-t',f'{L*slow+0.3:.3f}','-i',src,'-vf',vf,'-t',f'{L:.3f}']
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
out = WD + f'hook_{"preview" if SC < 1 else "1080"}.mp4'
encode(ins, fl, '[vout]', '[aout]', out, END, SC)
