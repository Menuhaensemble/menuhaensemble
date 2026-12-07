"""시안 B: 60s trailer — one continuous O mio audio bed, slow-motion montage, then synced soprano (wide/close), applause + credits."""
import sys, os
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from cinelib import *
SC=float(sys.argv[1]) if len(sys.argv)>1 else 0.5
OW,OH=int(W*SC)//2*2,int(H*SC)//2*2
CUT='/home/user/newgate/usercut/cut1.mp4'; RAW='/home/user/newgate/raw/05 O mio.mov'
WD='/home/user/newgate/work/trailer/'; os.makedirs(WD,exist_ok=True)
A0=104.0   # audio bed start in raw O mio
WIDE='crop=1215:2160:950:0'; CLOSE='crop=720:1280:1140:220'
# (out_start, out_end, src, src_start(for montage) or None=synced, crop, grade, slow, transition_into_next, xdur)
SH=[(0,5,'cut',0.5,None,M,0.75,'fade',0.9),
    (5,10,'cut',13.0,None,B,0.75,'fade',0.9),
    (10,15,'cut',75.0,None,A,0.75,'fade',0.9),
    (15,20,'cut',50.0,None,A,0.75,'fadeblack',1.2),
    (20,27,'raw',None,WIDE,BO,1,'fade',0.6),
    (27,36,'raw',None,CLOSE,BO,1,'fade',0.6),
    (36,42,'raw',None,WIDE,BO,1,'fade',0.6),
    (42,49,'raw',None,CLOSE,BO,1,'fade',0.8),
    (49,62,'raw',None,WIDE,BO,1,None,0)]
END=62.0
import subprocess
ins=[]; fl=[]
for i,(a,b,src,ss,crop,g,slow,tr,x) in enumerate(SH):
    L=b-a+x; o=WD+f'shot{i}.mp4'
    if src=='cut':
        vf=f"setpts=(PTS-STARTPTS)/{slow},fps=24,scale={OW}:{OH},setsar=1,{g},format=yuv420p"
        cmd=['ffmpeg','-v','error','-ss',str(ss),'-t',f'{L*slow+0.3:.3f}','-i',CUT,'-vf',vf,'-t',f'{L:.3f}']
    else:
        vf=f"fps=24,{crop},scale={OW}:{OH},setsar=1,{g},format=yuv420p"
        cmd=['ffmpeg','-v','error','-ss',f'{A0+a:.3f}','-t',f'{L:.3f}','-i',RAW,'-vf',vf]
    subprocess.run(cmd+['-an','-c:v','libx264','-preset','veryfast','-crf','16','-y',o],check=True)
    ins+=['-i',o]; fl.append(f"[{i}:v]setpts=PTS-STARTPTS[k{i}]")
NS=len(SH); ins+=['-ss',str(A0),'-t',str(END),'-i',RAW]
lv='k0'
for i in range(1,len(SH)):
    tr,x=SH[i-1][7],SH[i-1][8]
    fl.append(f"[{lv}][k{i}]xfade=transition={tr}:duration={x}:offset={SH[i][0]}[x{i}]"); lv=f'x{i}'
fl.append(f"[{lv}]{finish_chain(SC,OW,OH)}[v0]")
CAPS=[(0.8,4.6,cap('2026, 이웃과 함께하는 성탄 음악회','A Christmas Concert with Our Neighbors')),
      (5.6,9.6,cap('이 동네로 이사 온 지 세 달 된 교회','A church, three months in a new neighborhood')),
      (10.6,14.6,cap('처음 맞는 12월, 이웃을 초대했습니다','Their first December, they invited the neighbors')),
      (15.6,19.4,cap('새로 시작하는 교회에, 작은 힘이 되어','Grateful to stand with a church beginning again')),
      (21.5,27.0,cap('소프라노 송가은 · O mio babbino caro','Soprano · Gaeun Song')),
      (37.0,47.5,cap('성탄은, 하나님이 우리의 이웃이 되어 오신 날','The day God came to be our neighbor')),
      (53.5,END,credits_end())]
last=overlay_caps(ins,fl,'v0',CAPS,END,OW,OH,WD,NS+1)
fl.append(f"[{last}]fade=t=in:st=0:d=1.0,fade=t=out:st={END-1.2}:d=1.2[vout]")
fl.append(f"[{NS}:a]asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=1.5,afade=t=out:st={END-3}:d=3,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
encode(ins,fl,'[vout]','[aout]',f'/home/user/newgate/work/newgate_trailer_safe_{"preview" if SC<1 else "1080"}.mp4',END,SC)
