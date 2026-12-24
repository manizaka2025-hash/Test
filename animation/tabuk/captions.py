"""SRT captions, timed to the voice track.  captions.py OUT.srt"""
import sys,re
from timeline import *
def tc(t): m=int(round(t*1000)); return "%02d:%02d:%02d,%03d"%(m//3600000,m//60000%60,m//1000%60,m%1000)
def wrap(t):
    if len(t)<=42: return t
    w=t.split(); best=min(range(1,len(w)),key=lambda i:abs(len(" ".join(w[:i]))-len(" ".join(w[i:])))); return " ".join(w[:best])+"\n"+" ".join(w[best:])
out=[]
for _,_,_,ls in SCENES:
    for id,sp,tx,_ in ls:
        parts=[]; 
        for s in re.findall(r"[^.?!]+[.?!]+",tx):
            s=s.strip()
            while len(s)>80:
                c=[m.end() for m in re.finditer(r", ",s)] or [m.end() for m in re.finditer(" ",s)]; c=min(c,key=lambda q:abs(q-len(s)/2)); parts.append(s[:c].strip()); s=s[c:].strip()
            if parts and len(parts[-1])+len(s)<60: parts[-1]+=" "+s
            else: parts.append(s)
        n=sum(map(len,parts)); t=T0[id]
        for p in parts: d=(T1[id]-T0[id])*len(p)/n; out.append((t,t+d,p)); t+=d
with open(sys.argv[1],"w") as f:
    for i,(a,b,p) in enumerate(out): b=max(b,min(a+1.2,out[i+1][0] if i+1<len(out) else 1e9)); f.write(f"{i+1}\n{tc(a)} --> {tc(b)}\n{wrap(p)}\n\n")
