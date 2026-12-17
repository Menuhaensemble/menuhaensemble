import sys,os,subprocess
sys.path.insert(0,'/home/user/menuhaensemble/video-style/tools')
from cinelib import A, GOLD, GOLD2, IV, spaced
from caplib import F, CG, CG_IT
from PIL import Image, ImageDraw, ImageFilter
W,H=1080,1920
R='/tmp/claude-0/s/967157151719/scratchpad/pa/src/'; G3='/tmp/claude-0/s/967157151719/scratchpad/gw3/src/'; WD='/tmp/claude-0/s/967157151719/scratchpad/pa/wk/'; os.makedirs(WD,exist_ok=True)
SER5='noto-serif-kr-v32-korean_latin-500.ttf'; SER6='noto-serif-kr-v32-korean_latin-600.ttf'; SER3='noto-serif-kr-v32-korean_latin-300.ttf'
STAB='/tmp/claude-0/s/130106833929/scratchpad/c12/wk/stab/'
def src(n):
    if n=='FULL_concert': return R+'full_sil.mp4'
    if n.startswith('IMG_'): return G3+n+'.MOV'
    if n in('D3','D3E'): return R+'../ros/d3.mp4'
    if n=='B': return R+'../ros/b.mp4'
    if n=='SPL': return R+'split.mp4'
    return R+'c'+n+'.mov'
FOFF=3470.0
FC=lambda x:f"crop=607:1080:{x}:0,scale=1080:1920,colortemperature=temperature=4600:mix=0.7,colorbalance=rs=-0.06:rm=-0.07:rh=-0.03:gm=0.01,hue=s=0.88"
PH="scale=1080:1920"
AUD=",eq=contrast=1.07:saturation=1.08:gamma=1.04,colorbalance=rm=0.025:gm=0.005:bm=-0.03:rh=0.01:bh=-0.02,unsharp=5:5:0.35"
PC="crop=iw/1.6:ih/1.6:(iw-ow)*0.5:(ih-oh)*0.97,scale=2160:3840,zoompan=z='1+0.0014*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30"+AUD
LS="crop=ih*9/16/1.35:ih/1.35:(iw-ow)*0.5:(ih-oh)*0.9,scale=2160:3840,zoompan=z='1+0.0014*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30"+AUD
CN=lambda z,cx,cy:f"transpose=1,crop=iw/{z}:ih/{z}:(iw-ow)*{cx}:(ih-oh)*{cy},scale=1080:1920"
CR=lambda tr,z,cy:f"transpose={tr},crop=iw/{z}:ih/{z}:(iw-ow)*0.5:(ih-oh)*{cy},scale=1080:1920"+AUD
FZ=lambda x,y=230:f"crop=480:853:{x}:{y},scale=1080:1920,colortemperature=temperature=4600:mix=0.7,colorbalance=rs=-0.06:rm=-0.07:rh=-0.03:gm=0.01,hue=s=0.88"
DC=lambda cx,y0=300,h=1010:f"crop={int(h*9/16)}:{h}:(iw-ow)*{cx}:{y0},scale=1080:1920"
BC=lambda cx:DC(cx,345,945)
VS=[('IMG_8599',8.2,3.0,PC),('8828',2.0,2.0,CR(1,1.15,0.6)),('FULL_concert',3497.0-FOFF,1.8,FZ(1340)),
    ('8842',2.0,1.6,"crop=ih*9/16:ih:(iw-ow)*0.45:0,scale=1080:1920"+AUD),
    ('D3',17.0,2.0,DC(0.42)),('D3',21.6,2.0,DC(0.45)),('D3',34.2,2.2,DC(0.42)),
    ('D3',37.9,1.35,DC(0.4)),
    ('SPL',0.0,11.3,"null,tpad=stop_mode=clone:stop_duration=4.95")]
VOX=[('D3',37.9,1.7,14.6),('SPL',0.0,6.4,15.95)]
AU=[(3494.0-FOFF,3494.0-FOFF+14.9),(3517.5-FOFF,3517.5-FOFF+5.2)]
DREAM=("eq=contrast=1.05:gamma=1.02:saturation=1.06,colortemperature=temperature=3700:mix=0.55,colorbalance=rs=0.04:gs=0.01:bs=-0.05:rm=0.03:bm=-0.04:rh=0.04:gh=0.02:bh=-0.05,vignette=angle=PI/4.5,"
      "format=gbrp,split[ba][bb];[bb]gblur=sigma=30[bc];[ba][bc]blend=all_mode=screen:all_opacity=0.26,format=yuv420p,noise=alls=3:allf=t")
XF=0.35
ins=[];fv=[]
for k,(n_,st,d,v) in enumerate(VS):
    XD=0.0 if k==len(VS)-1 else XF
    ins+=['-ss',str(st),'-t',('6.4' if n_=='SPL' else f'{d+XD+0.05:.2f}'),'-i',src(n_)]
    nfr=int((d+XD+0.1)*30)
    kb="" if ("zoompan" in v or n_=='SPL') else (f",scale=2160:3840,zoompan=z='1.0+0.06*on/{nfr}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30" if k%2==0 else f",scale=2160:3840,zoompan=z='1.06-0.06*on/{nfr}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30")
    fv.append(f"[{k}:v]fps=30,{v}{kb},setsar=1,trim=duration={d+XD:.3f},setpts=PTS-STARTPTS[v{k}]")
n=len(VS); BODY=sum(x[2] for x in VS)
AST=[0.0,BODY-5.2]
for j,(a_,b_) in enumerate(AU):
    ins+=['-ss',str(a_),'-t',f'{b_-a_:.2f}','-i',src('FULL_concert')]
    fv.append(f"[{n+j}:a]aresample=48000,aformat=channel_layouts=stereo,afade=in:d={0.15 if j==0 else 0.5},volume={1.0 if j==0 else 3.2},afade=out:st={b_-a_-0.5:.2f}:d=0.5,adelay={int(AST[j]*1000)}:all=1[au{j}]")
for q,(sn,st,du,at) in enumerate(VOX):
    ins+=['-ss',str(st),'-t',f'{du:.2f}','-i',src(sn)]
    fv.append(f"[{n+len(AU)+q}:a]aresample=48000,aformat=channel_layouts=stereo,volume=1.6,afade=in:d=0.3,afade=out:st={du-0.4:.2f}:d=0.4,adelay={int(at*1000)}:all=1[vx{q}]")
xs=[];lastv='v0';t=VS[0][2]
for k in range(1,n):
    xs.append(f"[{lastv}][v{k}]xfade=transition=fade:duration={XF}:offset={t:.3f}[x{k}]"); lastv=f'x{k}'; t+=VS[k][2]
fl=fv+xs+[f'[{lastv}]null[cv]', "[au0][au1][vx0][vx1]amix=inputs=4:normalize=0:duration=longest[ca]", f"[cv]{DREAM}[d]"]
n=n+len(AU)+len(VOX)
END=BODY
last='pad'
def grad(y0,y1,cy,a=130):
    g=Image.new('RGBA',(W,H),(0,0,0,0)); gd=ImageDraw.Draw(g)
    for yy in range(y0,y1):
        t_=1-abs(yy-cy)/((y1-y0)/2); gd.line((0,yy,W,yy),fill=(10,6,4,int(a*max(0,t_)**0.8)))
    return g
def shadowed(im,base):
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); a_=im.split()[3].filter(ImageFilter.GaussianBlur(9)); sh.putalpha(a_.point(lambda v:min(255,int(v*0.9))))
    return Image.alpha_composite(Image.alpha_composite(base,sh),im)
def cap(l1,l2,en=None,big=False,series=None,dark=False):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); y=1250
    fs=72 if big else 60; f=F(SER6,fs)
    for k,t in enumerate([l1,l2]):
        if t: d.text((W/2,y+k*(fs+24)),t,font=f,fill=(255,252,246),anchor='mm',stroke_width=3,stroke_fill=(48,28,14,235))
    if en: d.text((W/2,y+2*(fs+24)-6),en,font=F(CG_IT,42),fill=(250,242,226),anchor='mm',stroke_width=2,stroke_fill=(48,28,14,220))
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(12)).point(lambda v:int(v*0.55)))
    return Image.alpha_composite(sh,im)
def title():
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.text((W/2,1180),'고요한 밤 거룩한 밤',font=F(SER6,72),fill=(255,248,232),anchor='mm')
    d.text((W/2,1275),'Silent Night',font=F(CG_IT,64),fill=(244,236,220),anchor='mm')
    spaced(d,W/2,1350,'메누하 앙상블과 객석, 다 함께',F(SER5,32),(255,252,246),2)
    return shadowed(im,grad(1060,1430,1250,135))
def band():
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((70,250,W-70,350),radius=50,fill=(250,244,232,228))
    d.text((W/2,300),'12.20 주일 오후 6:30  ·  로즐린한인교회 본당',font=F(SER6,38),fill=(70,42,20),anchor='mm')
    return im
def tag(t):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); f=F(SER5,30)
    w=d.textlength(t,font=f); d.rounded_rectangle((W/2-w/2-26,372,W/2+w/2+26,428),radius=28,fill=(196,164,106,215))
    d.text((W/2,400),t,font=f,fill=(30,18,8),anchor='mm'); return im
def scap(t,y,who):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.text((W/2,y),t,font=F(SER6,58),fill=(255,252,246),anchor='mm',stroke_width=3,stroke_fill=(48,28,14,235))
    f=F(SER5,28); w=d.textlength(who,font=f); yy=y-62
    d.rounded_rectangle((W/2-w/2-20,yy-22,W/2+w/2+20,yy+22),radius=22,fill=(250,244,232,215)); d.text((W/2,yy),who,font=f,fill=(70,42,20),anchor='mm')
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(12)).point(lambda v:int(v*0.5)))
    return Image.alpha_composite(sh,im)
caps=[(0.0,15.95,band()),
      (0.0,8.4,tag('지난 12.12 · 뉴욕충신교회 공연 실황')),
      (8.4,14.6,tag('로즐린한인교회 · 글로리아 찬양대 연습')),
      (0.1,3.0,cap('올해는','같이 불러요',big=True)),
      (3.1,8.3,cap('지난 12월 12일,','객석이 함께 부른 고요한 밤','Silent Night, sung together')),
      (8.5,11.5,cap('12월 20일 주일 저녁,','이번엔 로즐린에서')),
      (11.6,14.5,cap('글로리아 찬양대와','다시 함께')),
      (14.7,15.9,cap('"이제 여러분을','초대합니다"')),
      (16.2,17.75,scap('"12월 20일"',850,'글로리아 찬양대')),
      (17.8,19.2,scap('"6시 30분에"',850,'글로리아 찬양대')),
      (19.25,20.9,scap('"로즐린한인교회에서 만나요"',850,'글로리아 찬양대')),
      (20.95,22.35,scap('"만나요!"',1110,'솔리스트'))]
from PIL import ImageFilter as IF
def leak(side):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    cx=W*(0.05 if side==0 else 0.95)
    for r,a in [(900,40),(650,70),(420,95)]:
        d.ellipse((cx-r,H*0.25-r,cx+r,H*0.25+r),fill=(255,170,90,a))
    return im.filter(IF.GaussianBlur(120))
for j,(s,e,im) in enumerate(caps):
    p=WD+f'c{j}.png'; im.save(p); ins+=['-loop','1','-framerate','30','-t',f'{e-s:.3f}','-i',p]; fd=0.35
    fl.append(f"[{n+j}:v]format=rgba,fade=t=in:st=0:d={fd}:alpha=1,fade=t=out:st={e-s-fd:.3f}:d={fd}:alpha=1,setpts=PTS+{s:.3f}/TB[c{j}]")
    yexp="0" if j==0 else f"if(lt(t-{s:.3f}\\,0.7)\\,40*(1-(t-{s:.3f})/0.7)\\,0)"
    fl.append(f"[{last}][c{j}]overlay=x=0:y='{yexp}':eval=frame:eof_action=pass[w{j}]"); last=f'w{j}'
LK=[]
for q,(lt,sd) in enumerate(LK):
    p=WD+f'lk{q}.png'; leak(sd).save(p); ins+=['-loop','1','-framerate','30','-t','1.2','-i',p]
    fl.append(f"[{n+len(caps)+q}:v]format=rgba,fade=t=in:st=0:d=0.5:alpha=1,fade=t=out:st=0.6:d=0.6:alpha=1,setpts=PTS+{lt-0.5:.3f}/TB[lk{q}]")
for q in range(len(LK)):
    fl.append(f"[{last}][lk{q}]overlay=0:0:eof_action=pass[wl{q}]"); last=f'wl{q}'
def endc():
    im=Image.new('RGBA',(W,H),(0,0,0,170)); d=ImageDraw.Draw(im)
    d.text((W/2,585),'Merry Christmas',font=F(CG_IT,64),fill=(214,180,118),anchor='mm')
    d.text((W/2,680),'제5회 로즐린',font=F(SER6,72),fill=(255,248,232),anchor='mm')
    d.text((W/2,770),'크리스마스 콘서트',font=F(SER6,72),fill=(255,248,232),anchor='mm')
    spaced(d,W/2,850,'낯선 땅, 거룩한 밤',F(SER5,34),(236,222,190),3)
    d.line((W/2-40,905,W/2+40,905),fill=GOLD,width=2)
    d.text((W/2,975),'12.20 주일 오후 6:30',font=F(SER6,58),fill=(255,252,246),anchor='mm')
    d.text((W/2,1045),'6:10 입장',font=F(SER5,36),fill=(236,222,190),anchor='mm')
    d.text((W/2,1120),'로즐린한인교회 본당',font=F(SER5,42),fill=(255,252,246),anchor='mm')
    d.text((W/2,1175),'108 Warner Ave, Roslyn Heights',font=F(CG,36),fill=(236,222,190),anchor='mm')
    d.text((W/2,1260),'전석 초대 · 예약 없이도 입장 가능',font=F(SER5,36),fill=(255,252,246),anchor='mm')
    d.text((W/2,1340),'roslynkmc.com/christmas2026',font=F(CG,40),fill=(255,248,232),anchor='mm')
    return im
p=WD+'end.png'; endc().save(p); k=n+len(caps)+len(LK)
ins+=['-loop','1','-framerate','30','-t','5.0','-i',p]
fl.append(f"[{k}:v]format=rgba,fade=t=in:st=0:d=0.8:alpha=1,setpts=PTS+{BODY-4.9:.3f}/TB[ee]"); fl.append(f"[{last}][ee]overlay=0:0:eof_action=pass[vv]")
fl.append("[d]null[pad]")
fl.append(f"[ca]afade=out:st={END-1.5:.2f}:d=1.5,loudnorm=I=-16:TP=-1.5:LRA=11[aa]")
out='/tmp/claude-0/s/967157151719/scratchpad/pa/20261217_로즐린_홍보A_고요한밤_v15.mp4'
r=subprocess.run(['ffmpeg','-v','error',*ins,'-filter_complex',';'.join(fl),'-map','[vv]','-map','[aa]','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-ac','2','-ar','48000','-t',f'{END:.3f}','-movflags','+faststart','-y',out],capture_output=True,text=True)
print(r.stderr[-2000:] if r.returncode else f'OK {out} {END:.2f}')
