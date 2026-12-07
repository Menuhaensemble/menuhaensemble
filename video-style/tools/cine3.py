"""v3: duo2 moved before duo1, emotional dissolves/fade-to-black, warmer grade + bloom. usage cine3.py 0.5|1"""
import sys, subprocess, os
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from caplib import F, CG, CG_IT, Image, ImageDraw
SC = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
W, H = 1080, 1920
OW, OH = int(W*SC)//2*2, int(H*SC)//2*2
SRC = '/home/user/newgate/usercut/cut1.mp4'
WD = '/home/user/newgate/work/cine3/'; os.makedirs(WD, exist_ok=True)
DUR = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',SRC]).decode())
TOP, PIC = 210, 1220; CAP1, CAP2 = 1505, 1568
IV=(242,237,227); GOLD=(168,135,79); GOLD2=(196,164,106)
KR='noto-serif-kr-v32-korean_latin-300.ttf'
def spaced(d,cx,y,text,font,fill,sp):
    ws=[d.textlength(c,font=font) for c in text]; x=cx-(sum(ws)+sp*(len(text)-1))/2
    for c,w in zip(text,ws): d.text((x,y),c,font=font,fill=fill,anchor='lm'); x+=w+sp
def cap(ko,en):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    spaced(d,W/2,CAP1,ko,F(KR,40),IV,6 if len(ko)<20 else 3)
    if en: d.text((W/2,CAP2),en,font=F(CG_IT,36),fill=GOLD2,anchor='mm')
    return im
def label():
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    spaced(d,W/2,92,'MENUHA ENSEMBLE',F('cormorant-garamond-v21-latin-500.ttf',34),(226,220,208),10)
    spaced(d,W/2,140,'DEC 6, 2026  ·  NEW GATE CHURCH OF NEW YORK',F('cormorant-garamond-v21-latin-500.ttf',25),(200,170,112),4); return im
def ending():
    im=Image.new('RGBA',(W,H),(8,8,10,235)); d=ImageDraw.Draw(im)
    d.text((W/2,760),'Merry Christmas',font=F(CG_IT,120),fill=GOLD2,anchor='mm')
    spaced(d,W/2,900,'함께해 주신 모든 이웃에게, 감사를 담아',F(KR,40),IV,4)
    d.line((W/2-40,990,W/2+40,990),fill=GOLD,width=2)
    spaced(d,W/2,1050,'MENUHA ENSEMBLE',F(CG,30),IV,12); spaced(d,W/2,1100,'NEW YORK  ·  2026',F(CG,20),GOLD,8); return im

M  = "colortemperature=temperature=5000:mix=0.7,colorbalance=bs=-0.05:rh=0.03:bh=-0.04"
A  = "colortemperature=temperature=4300:mix=0.8,colorbalance=gs=0.03:bs=-0.08:gm=0.05:bm=-0.08:rh=0.03:gh=0.02:bh=-0.05,hue=s=0.85,eq=gamma=1.05"
B  = "colortemperature=temperature=3300:mix=1,colorbalance=rs=0.04:gs=0.03:bs=-0.18:rm=0.05:gm=0.05:bm=-0.20:rh=0.05:gh=0.04:bh=-0.12,hue=s=0.78"
COMMON = "eq=contrast=1.07:gamma=1.02,curves=r='0/0.03 0.5/0.52 1/0.98':g='0/0.02 0.5/0.5 1/0.97':b='0/0.03 0.5/0.47 1/0.92',vignette=angle=PI/4.5"
CUTS=[0,11.25,24.5417,40.125,72.5417,85.0,DUR]
ORDER=[0,1,4,2,3,5]                       # duo2 moved before duo1
GR={0:M,1:B,2:A,3:A,4:A,5:"colortemperature=temperature=3600:mix=1,colorbalance=rs=0.05:bs=-0.16:rm=0.07:gm=-0.01:bm=-0.17:rh=0.05:gh=0.02:bh=-0.10,hue=s=0.8,eq=gamma=1.10"}
TR=[('fade',1.2),('fade',1.0),('fade',0.8),('fadeblack',1.5),('fadeblack',1.8)]
d=[CUTS[k+1]-CUTS[k] for k in ORDER]
st=[0.0]
for i in range(1,6): st.append(st[-1]+d[i-1]-TR[i-1][1])
END=st[-1]+d[-1]
S=st
CAPS=[
 (S[0]+0.8,S[0]+5.4,cap('2026, 이웃과 함께하는 성탄 음악회','A Christmas Concert with Our Neighbors')),
 (S[0]+6.0,S[0]+9.6,cap('피아노 양지혜','Piano · Jihye Yang')),
 (S[1]+1.2,S[1]+6.2,cap('이 동네로 이사 온 지 세 달 된 교회','A church, three months in a new neighborhood')),
 (S[1]+6.8,S[1]+11.6,cap('처음 맞는 12월, 이웃을 초대했습니다','Their first December, they invited the neighbors')),
 (S[2]+1.0,S[2]+7.5,cap('바이올린 진요셉 · 진찬희, 형제의 듀오','Joseph Jin & Chanhee Jin · Shostakovich')),
 (S[4]+2.0,S[4]+7.5,cap('첼로 진은애','Cello · Eunae Jin')),
 (S[4]+11.0,S[4]+19.0,cap('새로 시작하는 교회에, 작은 힘이 되어','Grateful to stand with a church beginning again')),
 (S[4]+21.5,S[4]+29.0,cap('누군가를 만나고, 누군가에게 사랑받는 것','Every story begins with love')),
 (S[5]+1.5,S[5]+7.5,cap('소프라노 송가은 · O mio babbino caro','Soprano · Gaeun Song')),
 (S[5]+11.5,END-5.6,cap('성탄은, 하나님이 우리의 이웃이 되어 오신 날','The day God came to be our neighbor')),
 (END-5.0,END,ending()),
]
ins=[]; fl=[]
n=6
for i,k in enumerate(ORDER):
    ins+=['-ss',f'{CUTS[k]:.4f}','-t',f'{CUTS[k+1]-CUTS[k]:.4f}','-i',SRC]
    fl.append(f"[{i}:v]setpts=PTS-STARTPTS,scale={OW}:{OH},setsar=1,fps=24,format=yuv420p,{GR[k]},trim=duration={d[i]:.4f}[q{i}]")
    fl.append(f"[{i}:a]asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,atrim=duration={d[i]:.4f}[p{i}]")
lv,la='q0','p0'
for i in range(1,n):
    t,x=TR[i-1]
    fl.append(f"[{lv}][q{i}]xfade=transition={t}:duration={x}:offset={st[i]:.4f}[x{i}]"); lv=f'x{i}'
    fl.append(f"[{la}][p{i}]acrossfade=d={x}:c1=qsin:c2=qsin[y{i}]"); la=f'y{i}'
ph=int(PIC*SC)//2*2; pt=int(TOP*SC)//2*2
fl.append(f"[{lv}]{COMMON},format=gbrp,split[ba][bb];[bb]gblur=sigma={16*SC},eq=brightness=-0.05[bc];[ba][bc]blend=all_mode=screen:all_opacity=0.2,format=yuv420p,"
          f"noise=alls=5:allf=t,crop={OW}:{ph}:0:(ih-{ph})/2-{int(40*SC)},pad={OW}:{OH}:0:{pt}:black[v0]")
def png(im,name):
    p=WD+name; im.resize((OW,OH),Image.LANCZOS).save(p); return p
ins+=['-loop','1','-framerate','24','-t',f'{END:.3f}','-i',png(label(),'label.png')]
fl.append("[v0][6:v]overlay=0:0:shortest=1[v1]"); last='v1'
for j,(s,e,im) in enumerate(CAPS):
    ins+=['-loop','1','-framerate','24','-t',f'{e-s:.3f}','-i',png(im,f'c{j:02d}.png')]
    fd=0.9
    fl.append(f"[{7+j}:v]format=rgba,fade=t=in:st=0:d={fd}:alpha=1,fade=t=out:st={e-s-fd:.3f}:d={fd}:alpha=1,setpts=PTS+{s:.3f}/TB[c{j}]")
    fl.append(f"[{last}][c{j}]overlay=0:0:eof_action=pass[w{j}]"); last=f'w{j}'
fl.append(f"[{last}]fade=t=in:st=0:d=1.0,fade=t=out:st={END-1.0:.3f}:d=1.0[vout]")
fl.append(f"[{la}]afade=t=in:d=0.6,afade=t=out:st={END-4:.3f}:d=4,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
out=f'/home/user/newgate/work/newgate_cinematic_v31_{"preview" if SC<1 else "1080"}.mp4'
r=subprocess.run(['ffmpeg','-v','error',*ins,'-filter_complex',';'.join(fl),'-map','[vout]','-map','[aout]',
  '-c:v','libx264','-preset','veryfast' if SC<1 else 'medium','-crf','23' if SC<1 else '19','-pix_fmt','yuv420p',
  '-c:a','aac','-b:a','160k','-ar','48000','-t',f'{END:.3f}','-movflags','+faststart','-y',out],capture_output=True,text=True)
print(r.stderr[-2000:] if r.returncode else f'OK {out} {END:.2f}', [round(x,2) for x in st])
