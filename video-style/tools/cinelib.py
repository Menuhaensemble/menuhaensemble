import sys, subprocess, os
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from caplib import F, CG, CG_IT, Image, ImageDraw
W, H = 1080, 1920
TOP, PIC = 330, 1110; CAP1, CAP2 = 1505, 1568
IV=(242,237,227); GOLD=(168,135,79); GOLD2=(196,164,106); GREY=(150,144,134)
KR='noto-serif-kr-v32-korean_latin-300.ttf'
def spaced(d,cx,y,text,font,fill,sp):
    ws=[d.textlength(c,font=font) for c in text]; x=cx-(sum(ws)+sp*(len(text)-1))/2
    for c,w in zip(text,ws): d.text((x,y),c,font=font,fill=fill,anchor='lm'); x+=w+sp
def cap(ko,en,maxw=690):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    size=40; sp=6 if len(ko)<20 else 3
    while True:
        f=F(KR,size); w=sum(d.textlength(c,font=f) for c in ko)+sp*(len(ko)-1)
        if w<=maxw or size<=30: break
        size-=1; sp=min(sp,2)
    spaced(d,W/2,CAP1,ko,f,IV,sp)
    if en:
        es=36
        while d.textlength(en,font=F(CG_IT,es))>maxw and es>28: es-=1
        d.text((W/2,CAP2),en,font=F(CG_IT,es),fill=GOLD2,anchor='mm')
    return im
def label():
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    spaced(d,W/2,258,'MENUHA ENSEMBLE',F('cormorant-garamond-v21-latin-500.ttf',34),(226,220,208),10)
    spaced(d,W/2,300,'DEC 6, 2026  ·  NEW GATE CHURCH OF NEW YORK',F('cormorant-garamond-v21-latin-500.ttf',25),(200,170,112),4); return im
def ending():
    im=Image.new('RGBA',(W,H),(8,8,10,235)); d=ImageDraw.Draw(im)
    d.text((W/2,760),'Merry Christmas',font=F(CG_IT,120),fill=GOLD2,anchor='mm')
    spaced(d,W/2,900,'함께해 주신 모든 이웃에게, 감사를 담아',F(KR,40),IV,4)
    d.line((W/2-40,990,W/2+40,990),fill=GOLD,width=2)
    spaced(d,W/2,1050,'MENUHA ENSEMBLE',F(CG,30),IV,12); spaced(d,W/2,1100,'NEW YORK  ·  2026',F(CG,20),GOLD,8); return im
def credits_end():
    im=Image.new('RGBA',(W,H),(8,8,10,232)); d=ImageDraw.Draw(im)
    d.text((W/2,640),'Merry Christmas',font=F(CG_IT,120),fill=GOLD2,anchor='mm')
    spaced(d,W/2,770,'함께해 주신 모든 이웃에게, 감사를 담아',F(KR,38),IV,4)
    d.line((W/2-40,850,W/2+40,850),fill=GOLD,width=2)
    rows=[('VIOLIN','진요셉 · 진찬희'),('CELLO','진은애'),('PIANO','양지혜'),('SOPRANO','송가은')]
    for i,(r,n) in enumerate(rows):
        y=920+i*62
        spaced(d,W/2-30,y,r,F(CG,22),GOLD,8) if False else None
        d.text((W/2-24,y),r,font=F(CG,28),fill=GOLD,anchor="rm"); d.text((W/2+24,y),n,font=F(KR,32),fill=IV,anchor='lm')
    spaced(d,W/2,1240,'MENUHA ENSEMBLE',F(CG,30),IV,12)
    spaced(d,W/2,1290,'NEW GATE CHURCH OF NEW YORK  ·  2026',F(CG,20),GOLD,6); return im
M  = "colortemperature=temperature=5000:mix=0.7,colorbalance=bs=-0.05:rh=0.03:bh=-0.04"
A  = "colortemperature=temperature=4300:mix=0.8,colorbalance=gs=0.03:bs=-0.08:gm=0.05:bm=-0.08:rh=0.03:gh=0.02:bh=-0.05,hue=s=0.85,eq=gamma=1.05"
B  = "colortemperature=temperature=3300:mix=1,colorbalance=rs=0.04:gs=0.03:bs=-0.18:rm=0.05:gm=0.05:bm=-0.20:rh=0.05:gh=0.04:bh=-0.12,hue=s=0.78"
BO = "colortemperature=temperature=3600:mix=1,colorbalance=rs=0.05:bs=-0.16:rm=0.07:gm=-0.01:bm=-0.17:rh=0.05:gh=0.02:bh=-0.10,hue=s=0.8,eq=gamma=1.10"
COMMON = "eq=contrast=1.07:gamma=1.02,curves=r='0/0.03 0.5/0.52 1/0.98':g='0/0.02 0.5/0.5 1/0.97':b='0/0.03 0.5/0.47 1/0.92',vignette=angle=PI/4.5"
def finish_chain(SC,OW,OH):
    ph=int(PIC*SC)//2*2; pt=int(TOP*SC)//2*2
    return (f"{COMMON},format=gbrp,split[ba][bb];[bb]gblur=sigma={16*SC},eq=brightness=-0.05[bc];[ba][bc]blend=all_mode=screen:all_opacity=0.2,format=yuv420p,"
            f"noise=alls=5:allf=t,crop={OW}:{ph}:0:(ih-{ph})/2-{int(40*SC)},pad={OW}:{OH}:0:{pt}:black")
def overlay_caps(ins, fl, last, caps, END, OW, OH, WD, first_idx):
    def png(im,name):
        p=WD+name; im.resize((OW,OH),Image.LANCZOS).save(p); return p
    ins+=['-loop','1','-framerate','24','-t',f'{END:.3f}','-i',png(label(),'label.png')]
    fl.append(f"[{last}][{first_idx}:v]overlay=0:0:shortest=1[lv]"); last='lv'
    for j,(s,e,im) in enumerate(caps):
        ins+=['-loop','1','-framerate','24','-t',f'{e-s:.3f}','-i',png(im,f'c{j:02d}.png')]
        fd=0.9
        fl.append(f"[{first_idx+1+j}:v]format=rgba,fade=t=in:st=0:d={fd}:alpha=1,fade=t=out:st={e-s-fd:.3f}:d={fd}:alpha=1,setpts=PTS+{s:.3f}/TB[c{j}]")
        fl.append(f"[{last}][c{j}]overlay=0:0:eof_action=pass[w{j}]"); last=f'w{j}'
    return last
def encode(ins, fl, vmap, amap, out, END, SC):
    r=subprocess.run(['ffmpeg','-v','error',*ins,'-filter_complex',';'.join(fl),'-map',vmap,'-map',amap,
      '-c:v','libx264','-preset','veryfast' if SC<1 else 'medium','-crf','23' if SC<1 else '19','-pix_fmt','yuv420p',
      '-c:a','aac','-b:a','160k','-ar','48000','-t',f'{END:.3f}','-movflags','+faststart','-y',out],capture_output=True,text=True)
    print(r.stderr[-2500:] if r.returncode else f'OK {out} {END:.2f}')
