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
RAW2 = S + 'IMG_4659.MOV'   # 정면 고정 카메라 (대표 12/11 업로드): 배우 연기·카메라 앞 대사
PIANO2 = S + 'IMG_3376.MOV'   # 피아노 옆모습 (대표 12/11 업로드)
KR5 = 'noto-serif-kr-v32-korean_latin-500.ttf'

def box(x, y, w): h = int(w*16/9)//2*2; return f'crop={w}:{h}:{x}:{y}'
FULL4K, FULLHD = box(0, 0, 2160), box(0, 0, 1080)
VIOL, CELLO, WIDE = box(150, 860, 1000), box(1000, 940, 1000), box(230, 640, 1720)
ACT = box(0, 0, 1215)
PIANO = box(0, 900, 1600)

# 대표 피드백 12/11: "노래가 장례식 같다. 캐럴이나 따뜻하고 좋은 걸로. 더 재밌게."
BGM = '/tmp/claude-0/s/967157151719/scratchpad/o1212/yt7/m22src'; BGM_SS = 71.24   # 2022 로즐린 크리스마스 메들리(대표 지정 12/11), 끝 화음이 안내 화면과 맞도록
# (dur, src, ss, crop, speed, own-audio gain, unused, stamp, caption ko, caption en)
# 재밌는 컷 (대표 12/11 "컷도 더 재밌는 거"): 셀카 걷기, 37분 연습 빨리감기, 카메라 앞 깜짝 등장, 웃는 얼굴
INTRO = 4.4   # 훅: 배우가 카메라로 다가와 관객에게 묻는 장면(현장 소리만), 끝나면 메들리 시작
# 대표 12/11: "재미없어" → "배우 연기하는 장면 많이 넣어줘". 재미는 사람에게서: 배우 대사·카메라 앞 장면 비중 크게
SH = [
 (4.4, RAW2, 2182.0, box(2200, 0, 1215), 1, 1.0, 0, '#클래식 공연에\n배우가 오면 생기는 일', '권사님, 권사님에게 성탄이란?', 'Deaconess, what does Christmas mean to you?'),
 (1.6, S+'IMG_3260.MOV', 1.5, FULL4K, 1, 0.3, 0, '12.9  ·  1:32 AM', '공연 사흘 전, 새벽 1시 반', 'Three days to go'),
 (1.2, S+'IMG_5360.MOV', 2.6, FULL4K, 1, 0.3, 0, '12.10  ·  1:47 PM', '출발!', "Let's go"),
 (1.2, S+'IMG_5360.MOV', 11.6, FULL4K, 1, 0.3, 0, '1:48 PM', '연습보다 크로플 먼저', 'Croffle before practice'),
 (1.2, S+'IMG_3374.MOV', 2.6, FULL4K, 1, 0.3, 0, '1:50 PM', '악보는 커피랑 봐야 들어온다', 'Scores read better with coffee'),
 (1.2, S+'IMG_3322.MOV', 1.0, FULLHD, 1, 0.3, 0, '2:43 PM', '교회 도착', 'Arrived'),
 (1.6, S+'IMG_3375.MOV', 12.0, FULL4K, 1, 0.3, 0, '2:45 PM', '리허설 전, 함께 기도', 'A prayer before we begin'),
 (1.6, RAW, 300.0, WIDE, 375, 0, 0, '3:14 PM', '37분 연습을 2초로', '37 minutes in 2 seconds'),
 (1.6, RAW, 1298.0, ACT, 1, 0.5, 0, '3:35 PM', '이번 공연엔 연극 배우님들이 함께', 'This time, with actors'),
 (2.4, RAW2, 1465.6, box(1407, 150, 1000), 1, 0.9, 0, '3:35 PM', '연주 옆에서, 연극이 시작된다', 'A play begins beside the music'),
 (1.2, RAW, 1404.0, ACT, 1, 0.6, 0, '3:37 PM', '연주 위에 대사가 얹히는 순간', 'Lines over music'),
 (1.2, PIANO2, 72.5, box(1600, 0, 1215), 1, 0, 0, '3:37 PM', '', ''),
 (2.4, RAW, 1441.6, FULL4K, 1, 0.7, 0, '3:38 PM', '(배우님, 카메라 습격)', '(camera ambush)'),
 (2.0, RAW2, 2185.6, box(2150, 0, 1215), 1, 1.0, 0, '3:47 PM', '그럼 집사님에게 성탄이란?', 'And to you, Deacon?'),
 (1.2, RAW, 2004.5, ACT, 1, 0.3, 0, '3:47 PM', '(미소 포착)', ''),
 (2.0, RAW, 2083.6, box(400, 200, 1300), 1, 0.8, 0, '3:48 PM', '(웃참 실패)', '(failed to keep a straight face)'),
 (1.2, PIANO2, 160.0, box(1600, 0, 1215), 1, 0, 0, '3:50 PM', '', ''),
 (2.4, RAW2, 2311.6, box(1500, 100, 1000), 1, 0.6, 0, '3:54 PM', '리허설 끝. 인사 연습까지 완벽', 'Even the bow is rehearsed'),
 (2.4, S+'IMG_5364.MOV', 1.8, FULL4K, 1, 0.3, 0, '4:28 PM', '나머지는 오늘 저녁, 무대에서', 'The rest: tonight, on stage'),
 (4.8, RAW, 284.2, WIDE, 1, 0, 0, 'END', '', ''),
]
END = sum(x[0] for x in SH)

def shadow_text(im, xy, text, font, fill, anchor, sp=0):
    lay = Image.new('RGBA', im.size, (0,0,0,0)); d = ImageDraw.Draw(lay)
    if sp: spaced(d, xy[0], xy[1], text, font, (0,0,0,170), sp)
    else: d.text(xy, text, font=font, fill=(0,0,0,215), anchor=anchor)
    lay = lay.filter(ImageFilter.GaussianBlur(5)); im.alpha_composite(lay)
    d = ImageDraw.Draw(im)
    if sp: spaced(d, xy[0], xy[1], text, font, fill, sp)
    else: d.text(xy, text, font=font, fill=fill, anchor=anchor)

PB, PS, PM = 'Pretendard-Bold.otf', 'Pretendard-SemiBold.otf', 'Pretendard-Medium.otf'
CAP_Y = 1290   # 자막 박스 중심. 인스타 하단 UI(아래 ~420px)와 오른쪽 버튼 열(140px)을 피함 (디자인·리서치 데스크 12/11)

def overlay(stamp, ko, en):
    # 브이로그 자막 v9: Pretendard SemiBold, 박스 없이 부드러운 그림자 (스타일북: 굵은 고딕+알약 라벨 비선호)
    im = Image.new('RGBA', (W, H), (0,0,0,0)); d = ImageDraw.Draw(im)
    if stamp == 'EXP':   # 예상: 우아한 명조
        shadow_text(im, (W/2, 880), '(예상)', F('noto-serif-kr-v32-korean_latin-600.ttf', 84), IV+(255,), 'mm', sp=6)
        shadow_text(im, (W/2, 960), en, F(CG_IT, 44), (234,223,196,255), 'mm')
        shadow_text(im, (W/2, CAP_Y), ko, F('noto-serif-kr-v32-korean_latin-600.ttf', 54), IV+(255,), 'mm', sp=3)
        return im
    if ko.startswith('!REAL'):   # 현실: 반전 라벨
        ko = ko[len('!REAL'):].strip()
        shadow_text(im, (W/2, 880), '(현실)', F(PB, 84), (255,255,255,255), 'mm')
        shadow_text(im, (W/2, 960), '(reality)', F(PM, 34), (234,223,196,255), 'mm')
    if stamp.startswith('#'):   # 첫 화면 상단 훅 문구
        for k, l in enumerate(stamp[1:].split('\n')):
            shadow_text(im, (W/2, 330 + k*84), l, F(PB, 66), (255,255,255,255), 'mm')
        stamp = ''
    if stamp:
        shadow_text(im, (64, 260), stamp, F(PM, 32), (255,255,255,255), 'lm')
    if ko:
        lines = ko.split('\n'); size = 50
        while max(d.textlength(l, font=F(PS, size)) for l in lines) > 800 and size > 38: size -= 1
        y0 = CAP_Y - (len(lines)-1)*size*0.65
        for i, l in enumerate(lines):
            shadow_text(im, (W/2, y0 + i*size*1.3), l, F(PS, size), (255,255,255,255), 'mm')
        if en: shadow_text(im, (W/2, y0 + (len(lines)-1)*size*1.3 + size*0.95), en, F(PM, 30), (234,223,196,255), 'mm')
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
    if i > 0 and stamp == SH[i-1][7] and ko == SH[i-1][8]: fade = "null"   # 같은 자막이 이어지면 다시 깜빡이지 않게
    fl.append(f"[{b}:v]format=rgba,{fade}[g{i}]")
    fl.append(f"[{a}:v][g{i}]overlay=0:0:shortest=1,setpts=PTS-STARTPTS[v{i}]")
    fl.append(f"[{a}:a]asetpts=PTS-STARTPTS[a{i}]")
    t += dur
n = len(SH)
fl.append(''.join(f'[v{i}][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[vc][ac]')
bi = 2*n; ins += ['-ss', f'{BGM_SS:.3f}', '-t', f'{END-INTRO:.3f}', '-i', BGM]
fl.append(f"[{bi}:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.02,adelay={int(INTRO*1000)}:all=1[bed]")
fl.append("[ac]asplit=2[ac1][ac2]"); fl.append("[bed][ac2]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=400[bedd]")
fl.append(f"[ac1][bedd]amix=inputs=2:normalize=0,afade=t=out:st={END-1.2:.3f}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=disabled[aout]")
fl.append(f"[vc]fade=t=out:st={END-0.4:.3f}:d=0.4[vout]")
out = WD + f'vlog_{"preview" if SC < 1 else "1080"}.mp4'
r = subprocess.run(['ffmpeg','-v','error',*ins,'-filter_complex',';'.join(fl),'-map','[vout]','-map','[aout]',
    '-c:v','libx264','-preset','veryfast' if SC < 1 else 'medium','-crf','23' if SC < 1 else '19','-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','160k','-ar','48000','-t',f'{END:.3f}','-movflags','+faststart','-y',out], capture_output=True, text=True)
print(r.stderr[-2500:] if r.returncode else f'OK {out} {END:.2f}')
