import sys; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from brand import *
from cinelib import F, KR
WW,HH=2560,1440; cx,cy=WW/2,HH/2
NS='noto-sans-kr-v40-korean_latin-500.ttf'
def compose(bg, mark, word, sub, line):
    im=Image.new('RGBA',(WW,HH),bg+(255,)); d=ImageDraw.Draw(im)
    comma(im,cx,cy-150,80,mark)
    wordmark(im,cx,cy+8,132,word)
    d.line((cx-40,cy+100,cx+40,cy+100),fill=line,width=2)
    spaced(d,cx,cy+145,'ENSEMBLE MENUHA   ·   앙상블 메누하   ·   NEW YORK',F(NS,24),sub,6)
    return im
E=compose(PAPER,DAWN,INK,MUTE,DAWN2)
d=ImageDraw.Draw(E)
for y in range(1440-210,1440,12): d.line((0,y,WW,y),fill=(24,25,58,28) if False else (226,224,219),width=1)
E.convert('RGB').save('/home/user/newgate/work/yt/banner_E.jpg',quality=94)
Fv=compose(INK,DAWN2,PAPER,DAWN2,DAWN)
Fv.convert('RGB').save('/home/user/newgate/work/yt/banner_F.jpg',quality=94)
out=Image.new('RGB',(1546,423*2+30),(40,40,40))
for i,n in enumerate('EF'): out.paste(Image.open(f'/home/user/newgate/work/yt/banner_{n}.jpg').crop((507,508,2053,931)),(0,i*453))
out.save('/home/user/newgate/work/yt/mobile_preview3.jpg',quality=90)
