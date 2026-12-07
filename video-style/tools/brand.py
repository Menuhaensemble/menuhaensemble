"""MENUHA new brand (Instagram/website logo): comma mark + 'Menuha' serif. Colors from style.css."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cinelib import F, spaced, Image, ImageDraw
PAPER=(248,247,244); PAPER2=(239,237,232); INK=(24,25,58); INK2=(42,44,90); DAWN=(143,115,80); DAWN2=(203,181,148); MUTE=(106,106,128)
IS='instrument-serif-v5-latin-regular.ttf'; ISI='instrument-serif-v5-latin-italic.ttf'
def comma(img, cx, top, h, color):
    """layout.js #mark: viewBox 24x34, circle(11,10,r8) + bezier stroke 3.6 round. Drawn 4x supersampled."""
    S=4; s=h/34*S; W_=int(24*s)+8; H_=int(34*s)+8
    lay=Image.new('L',(W_,H_),0); d=ImageDraw.Draw(lay)
    d.ellipse(((11-8)*s,(10-8)*s,(11+8)*s,(10+8)*s),fill=255)
    P=[(18.4,12.6),(17.6,21),(13.4,27.4),(6,31.4)]; r=1.8*s
    for i in range(201):
        t=i/200; x=sum(c*p[0] for c,p in zip([(1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3],P)); y=sum(c*p[1] for c,p in zip([(1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3],P))
        d.ellipse((x*s-r,y*s-r,x*s+r,y*s+r),fill=255)
    lay=lay.resize((W_//S,H_//S),Image.LANCZOS)
    col=Image.new('RGBA',lay.size,color+(255,)); col.putalpha(lay)
    img.alpha_composite(col,(int(cx-12/24*lay.size[0]),int(top)))
def wordmark(img, cx, cy, size, color):
    d=ImageDraw.Draw(img); d.text((cx,cy),'Menuha',font=F(IS,size),fill=color,anchor='mm')
