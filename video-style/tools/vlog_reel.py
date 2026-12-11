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

# 대표 피드백 12/11: "노래가 장례식 같다. 캐럴이나 따뜻하고 좋은 걸로. 더 재밌게."
BGM = '/tmp/claude-0/s/967157151719/scratchpad/o1212/yt7/m22src'; BGM_SS = 70.05   # 2022 로즐린 크리스마스 메들리(대표 지정 12/11), 끝 화음이 안내 화면과 맞도록
# (dur, src, ss, crop, speed, own-audio gain, unused, stamp, caption ko, caption en)
# 재밌는 컷 (대표 12/11 "컷도 더 재밌는 거"): 셀카 걷기, 37분 연습 빨리감기, 카메라 앞 깜짝 등장, 웃는 얼굴
SH = [
 (1.6, S+'IMG_3377.MOV', 4.2, FULL4K, 1, 0.3, 0, '', '메누하 리허설 브이로그', 'Rehearsal vlog'),
 (2.0, S+'IMG_3260.MOV', 1.5, FULL4K, 1, 0.3, 0, '12.9  ·  1:32 AM', '새벽 1시 반. 체력 충전 중', 'Charging up'),
 (1.2, S+'IMG_3367.MOV', 8.4, FULL4K, 1.25, 0, 0, '12.10  ·  1:25 PM', '리허설 가는 날', 'Rehearsal day'),
 (1.6, S+'IMG_5360.MOV', 2.6, FULL4K, 1, 0.3, 0, '1:47 PM', '출발!', "Let's go"),
 (1.2, S+'IMG_5360.MOV', 11.6, FULL4K, 1, 0.3, 0, '', '일단 크로플부터', 'Croffle first'),
 (1.6, S+'IMG_3374.MOV', 2.6, FULL4K, 1, 0.3, 0, '1:50 PM', '커피 마시며 악보 한 번 더', 'One more look at the score'),
 (1.6, S+'IMG_5361.MOV', 7.0, FULL4K, 1, 0.3, 0, '1:51 PM', '충전 완료', 'Fully charged'),
 (1.6, S+'IMG_3322.MOV', 1.0, FULLHD, 1, 0.3, 0, '2:43 PM', '도착. 오늘의 순서', "Today's run-through"),
 (2.0, S+'IMG_3375.MOV', 12.0, FULL4K, 1, 0.3, 0, '2:45 PM', '리허설 전, 함께 기도', 'A prayer before we begin'),
 (2.4, RAW, 300.0, WIDE, 375, 0, 0, '3:14 PM', '37분 연습, 빨리 감기', 'Fast-forward'),
 (2.4, RAW, 1236.0, ACT, 1, 0.45, 0, '3:34 PM', '이번엔 대사도 합니다 (진짜로요)', 'Yes, we act this time'),
 (2.4, RAW, 1441.6, FULL4K, 1, 0.6, 0, '', '(갑자기 등장)', ''),
 (1.6, RAW, 300.0, CELLO, 1, 0, 0, '', '', ''),
 (1.6, RAW, 290.0, VIOL, 1, 0, 0, '', '', ''),
 (2.0, S+'IMG_3377.MOV', 0.0, FULL4K, 1, 0.3, 0, '4:01 PM', '리허설 끝!', 'Rehearsal done'),
 (1.6, S+'IMG_3324.MOV', 3.0, FULLHD, 1.25, 0, 0, '4:04 PM', '', ''),
 (2.4, S+'IMG_5364.MOV', 1.8, FULL4K, 1, 0.3, 0, '4:28 PM', '이제 진짜 공연만 남았다', 'Now, only the concert is left'),
 (4.8, RAW, 284.2, WIDE, 1, 0, 0, 'END', '', ''),
]
END = sum(x[0] for x in SH)

def shadow_text(im, xy, text, font, fill, anchor, sp=0):
    lay = Image.new('RGBA', im.size, (0,0,0,0)); d = ImageDraw.Draw(lay)
    if sp: spaced(d, xy[0], xy[1], text, font, (0,0,0,170), sp)
    else: d.text(xy, text, font=font, fill=(0,0,0,170), anchor=anchor)
    lay = lay.filter(ImageFilter.GaussianBlur(6)); im.alpha_composite(lay)
    d = ImageDraw.Draw(im)
    if sp: spaced(d, xy[0], xy[1], text, font, fill, sp)
    else: d.text(xy, text, font=font, fill=fill, anchor=anchor)

PB, PS, PM = 'Pretendard-Bold.otf', 'Pretendard-SemiBold.otf', 'Pretendard-Medium.otf'
CAP_Y = 1290   # 자막 박스 중심. 인스타 하단 UI(아래 ~420px)와 오른쪽 버튼 열(140px)을 피함 (디자인·리서치 데스크 12/11)

def overlay(stamp, ko, en):
    # 브이로그 자막: Pretendard + 반투명 둥근 박스 (대표 재검토 12/11, 시안 C)
    im = Image.new('RGBA', (W, H), (0,0,0,0)); d = ImageDraw.Draw(im)
    if stamp:
        f = F(PS, 30); w = d.textlength(stamp, font=f)
        d.rounded_rectangle((64, 260-21, 64+w+28, 260+21), radius=12, fill=(15,15,20,115))
        d.text((64+14, 260), stamp, font=f, fill=(255,255,255,255), anchor='lm')
    if ko:
        size = 52
        while d.textlength(ko, font=F(PB, size)) > 760 and size > 40: size -= 1
        fk = F(PB, size); fe = F(PM, 28)
        wk = d.textlength(ko, font=fk); we = d.textlength(en, font=fe) if en else 0
        hk = size*1.0; he = 28*1.15 if en else 0; gap = 6 if en else 0
        bw = max(wk, we) + 52; bh = hk + gap + he + 28

        cx = W/2
        top = CAP_Y - bh/2
        d.rounded_rectangle((cx-bw/2, top, cx+bw/2, top+bh), radius=18, fill=(15,15,20,140))
        d.text((cx, top+14+hk/2), ko, font=fk, fill=(255,255,255,255), anchor='mm')
        if en: d.text((cx, top+14+hk+gap+he/2), en, font=fe, fill=(234,223,196,230), anchor='mm')
    return im

def end_card():
    # 엔딩도 브이로그 톤 (대표 12/11): 어두운 전체 화면 대신 아래쪽만 그라데이션, 제목 한 줄만 명조, 나머지 Pretendard, 말 거는 문구
    im = Image.new('RGBA', (W, H), (0,0,0,0)); g = ImageDraw.Draw(im)
    for y in range(640, H):
        a = int(min(1, (y-640)/300) * 185); g.line((0, y, W, y), fill=(10,10,14,a))
    d = ImageDraw.Draw(im)
    d.text((W/2, 1000), '본 공연은 오늘 저녁, 직접 보러 오세요 :)', font=F(PS, 40), fill=(255,255,255,255), anchor='mm')
    spaced(d, W/2, 1095, '낯선 땅, 거룩한 밤', F('noto-serif-kr-v32-korean_latin-600.ttf', 68), IV, 4)
    d.text((W/2, 1162), 'A Strange Land, A Holy Night', font=F(PM, 30), fill=(234,223,196,235), anchor='mm')
    t = '12.12 SAT  ·  7:30 PM  ·  뉴욕충신교회'; f = F(PS, 34); w = d.textlength(t, font=f)
    d.rounded_rectangle((W/2-w/2-28, 1240-30, W/2+w/2+28, 1240+30), radius=18, fill=(15,15,20,150))
    d.text((W/2, 1240), t, font=f, fill=(255,255,255,255), anchor='mm')
    d.text((W/2, 1305), 'Choongsyn Korean Church, Flushing  ·  음악 + 연극  ·  입장 무료', font=F(PM, 28), fill=(234,223,196,235), anchor='mm')
    spaced(d, W/2, 1385, 'MENUHA ENSEMBLE', F(PS, 24), (255,255,255,220), 10)
    return im

GRADE = M + ",eq=contrast=1.05:saturation=1.05,vignette=angle=PI/5"
ins, fl, t = [], [], 0.0
for i, (dur, src, ss, crop, slow, ag, bg, stamp, ko, en) in enumerate(SH):
    o = WD + f's{i}.mp4'
    sp = slow
    vf = f"setpts=(PTS-STARTPTS)/{sp},fps=30,{crop},scale={OW}:{OH}:flags=lanczos,setsar=1,{GRADE},format=yuv420p"
    at = f"atempo={sp}," if sp <= 2 else "volume=0,"
    af = f"{at}aformat=sample_rates=48000:channel_layouts=stereo,volume={ag},afade=t=in:d=0.04,afade=t=out:st={dur-0.06:.3f}:d=0.06"
    skip = ['-skip_frame','nokey'] if sp > 10 else []
    subprocess.run(['ffmpeg','-v','error',*skip,'-ss',f'{ss:.3f}','-t',f'{dur*sp+0.1:.3f}','-i',src,'-vf',vf,'-af',af,'-t',f'{dur:.3f}',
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
bi = 2*n; ins += ['-ss', f'{BGM_SS:.3f}', '-t', f'{END:.3f}', '-i', BGM]
fl.append(f"[{bi}:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.02[bed]")
fl.append(f"[ac][bed]amix=inputs=2:normalize=0,afade=t=out:st={END-1.2:.3f}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=disabled[aout]")
fl.append(f"[vc]fade=t=out:st={END-0.4:.3f}:d=0.4[vout]")
out = WD + f'vlog_{"preview" if SC < 1 else "1080"}.mp4'
r = subprocess.run(['ffmpeg','-v','error',*ins,'-filter_complex',';'.join(fl),'-map','[vout]','-map','[aout]',
    '-c:v','libx264','-preset','veryfast' if SC < 1 else 'medium','-crf','23' if SC < 1 else '19','-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','160k','-ar','48000','-t',f'{END:.3f}','-movflags','+faststart','-y',out], capture_output=True, text=True)
print(r.stderr[-2500:] if r.returncode else f'OK {out} {END:.2f}')
