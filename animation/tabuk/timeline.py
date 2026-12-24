import os,soundfile as sf
from script import SCENES
W=os.environ["TABUK_WORK"]; T0={};T1={};SC={}; t=0.0
for name,lead,tail,ls in SCENES:
    s=t; t+=lead
    for id,sp,tx,gap in ls:
        d=sf.info(f"{W}/vo/{id}.wav").duration; T0[id]=t; T1[id]=t+d; t+=d+gap
    t+=tail; SC[name]=(s,t)
TOTAL=t; FPS=24
