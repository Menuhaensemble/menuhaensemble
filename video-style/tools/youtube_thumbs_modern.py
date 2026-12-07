import sys, subprocess
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from brand import *
from cinelib import F
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'youtube_thumbs.py')).read().split("GR=")[0].split("V=")[1].join(["V=",""]) if False else "")
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'youtube_thumbs.py')).read()
US,KRr,UN='NEW YORK','KOREA','ENSEMBLE MENUHA'
V=eval(src[src.index('V=')+2:src.index('GR=')].strip())
FR='/tmp/claude-0/s/967157151719/scratchpad/yt/fr/'; OUT='/home/user/newgate/work/thumbs_modern/'
import os; os.makedirs(OUT,exist_ok=True)
B9='noto-sans-kr-v40-korean_latin-900.ttf'; B5='noto-sans-kr-v40-korean_latin-500.ttf'
BRIGHT="colortemperature=temperature=5400:mix=0.5,colorbalance=bs=-0.04:gm=0.02:bm=-0.04,eq=brightness=0.04:contrast=1.04:saturation=1.05:gamma=1.08"
def frame(id_,k,w=1280,h=720,focus=0.5):
    s=Image.open(f'{FR}{id_}_maxres{k}.jpg').convert('RGB')
    g=s.convert('L'); W0,H0=s.size; px=g.load()
    rows=[sum(px[x,y] for x in range(0,W0,8))/(W0/8) for y in range(H0)]
    cols=[sum(px[x,y] for y in range(0,H0,8))/(H0/8) for x in range(W0)]
    y0=next(y for y in range(H0) if rows[y]>20); y1=H0-next(y for y in range(H0) if rows[H0-1-y]>20)
    x0=next(x for x in range(W0) if cols[x]>20); x1=W0-next(x for x in range(W0) if cols[W0-1-x]>20)
    y0+=4; y1-=4; x0+=4; x1-=4
    c=s.crop((x0,y0,x1,y1)); cw,ch=c.size; tr=w/h
    if cw/ch>tr: nw=int(ch*tr); l=int((cw-nw)*focus); c=c.crop((l,0,l+nw,ch))
    else: nh=int(cw/tr); c=c.crop((0,(ch-nh)//3,cw,(ch-nh)//3+nh))
    c=c.resize((w,h),Image.LANCZOS); p=OUT+'_a.png'; q=OUT+'_b.png'; c.save(p)
    subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',BRIGHT,'-y',q],check=True); return Image.open(q).convert('RGBA')
def fit(d,lines,name,maxw,start,minsz=44):
    s=start
    while s>minsz and max(d.textlength(l,font=F(name,s)) for l in lines)>maxw: s-=2
    return F(name,s)
def pill(d,x,y,text,bg,fg):
    f=F(B5,24); w=d.textlength(text,font=f)+40; d.rounded_rectangle((x,y,x+w,y+46),radius=23,fill=bg); d.text((x+20,y+23),text,font=f,fill=fg,anchor='lm')
def label(r): return {'NEW YORK':'NEW YORK','KOREA':'KOREA','ENSEMBLE MENUHA':'MENUHA'}[r]
def m1(i,id_,k,title,sub,region):
    im=frame(id_,k)
    sh=Image.new('L',(1,720)); sh.putdata([int(max(0,(y-330)/390)**1.4*215) for y in range(720)]); sh=sh.resize((1280,720))
    blk=Image.new('RGBA',(1280,720),(10,10,20,255)); blk.putalpha(sh); im.alpha_composite(blk); d=ImageDraw.Draw(im)
    pill(d,56,48,label(region),PAPER,INK)
    f=fit(d,title,B9,1000,112 if len(title)==1 else 92); lh=int(f.size*1.12); y=650-lh*len(title)-56
    for l in title: d.text((56,y),l,font=f,fill=(255,255,255)); y+=lh
    d.text((60,y+14),sub,font=fit(d,[sub],ISI,900,40,28),fill=DAWN2)
    comma(im,1200,40,44,PAPER)
    im.convert('RGB').save(f'{OUT}M1_{i+1:02d}.jpg',quality=92)
def m2(i,id_,k,title,sub,region):
    im=Image.new('RGBA',(1280,720),PAPER+(255,)); ph=frame(id_,k,740,720,0.55); im.alpha_composite(ph,(540,0)); d=ImageDraw.Draw(im)
    f=fit(d,title,B9,450,118 if len(title)==1 else 92,40); lh=int(f.size*1.15); blk=lh*len(title)+150; y=(720-blk)//2+90
    comma(im,64,48,50,DAWN)
    d.text((60,y-70),label(region),font=F(B5,28),fill=MUTE)
    d.line((60,y-34,120,y-34),fill=DAWN,width=3)
    for l in title: d.text((56,y),l,font=f,fill=INK); y+=lh
    d.text((60,y+16),sub,font=fit(d,[sub],ISI,450,42,24),fill=DAWN)
    im.convert('RGB').save(f'{OUT}M2_{i+1:02d}.jpg',quality=92)
for n in [18,26,22,2,28,14]:
    v=V[n-1]; m1(n-1,*v); m2(n-1,*v)
