import sys; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cinelib import F, KR, spaced, Image, ImageDraw
TEAL=(5,114,115); WHITE=(255,255,255); IVORY=(248,247,244)
MR='montserrat-v31-latin-regular.ttf'; MB='montserrat-v31-latin-800.ttf'; MM='montserrat-v31-latin-500.ttf'
def fit(d,text,font_name,target_w,sp=0):
    lo,hi=10,400
    while lo<hi:
        m=(lo+hi+1)//2; f=F(font_name,m)
        w=sum(d.textlength(c,font=f) for c in text)+sp*(len(text)-1)
        lo,hi=(m,hi) if w<=target_w else (lo,m-1)
    return F(font_name,lo)
def logo(d,cx,cy,w,fg=TEAL,bg=WHITE,inner_text=WHITE):
    s=w/1007; x0=cx-w/2; y0=cy-275*s/2
    d.rectangle((x0,y0,x0+1007*s,y0+275*s),fill=bg,outline=fg,width=max(2,int(8*s)))
    d.rectangle((x0+24*s,y0+24*s,x0+502*s,y0+249*s),fill=fg)
    sp=int(6*s); f=fit(d,'ENSEMBLE',MR,430*s,sp)
    spaced(d,x0+263*s,y0+137*s,'ENSEMBLE',f,inner_text,sp)
    f=fit(d,'MENUHA',MB,452*s,int(2*s))
    spaced(d,x0+757*s,y0+137*s,'MENUHA',f,fg,int(2*s))
WW,HH=2560,1440; cx,cy=WW/2,HH/2
# C: light ivory
c=Image.new('RGB',(WW,HH),IVORY); d=ImageDraw.Draw(c)
d.rectangle((0,0,WW,26),fill=TEAL); d.rectangle((0,HH-26,WW,HH),fill=TEAL)
logo(d,cx,cy-45,980)
spaced(d,cx,cy+150,'앙상블 메누하   ·   CLASSICAL MUSIC   ·   NEW YORK',F(MM,30) if False else F('noto-sans-kr-v40-korean_latin-500.ttf',30),TEAL,6)
c.save('/home/user/newgate/work/yt/banner_C.jpg',quality=94)
# D: teal with concert photo duotone
bg=Image.open('/home/user/newgate/work/yt/bg.png').convert('L').point(lambda v:int(v*0.55))
duo=Image.merge('RGB',[bg.point(lambda v:int(3+v*0.25)),bg.point(lambda v:int(70+v*0.55)),bg.point(lambda v:int(72+v*0.55))])
dd=Image.blend(duo,Image.new('RGB',(WW,HH),TEAL),0.35); d=ImageDraw.Draw(dd)
logo(d,cx,cy-45,980)
spaced(d,cx,cy+150,'앙상블 메누하   ·   CLASSICAL MUSIC   ·   NEW YORK',F('noto-sans-kr-v40-korean_latin-500.ttf',30),WHITE,6)
dd.save('/home/user/newgate/work/yt/banner_D.jpg',quality=94)
out=Image.new('RGB',(1546,423*2+30),(40,40,40))
for i,n in enumerate('CD'): out.paste(Image.open(f'/home/user/newgate/work/yt/banner_{n}.jpg').crop((507,508,2053,931)),(0,i*453))
out.save('/home/user/newgate/work/yt/mobile_preview2.jpg',quality=90)
