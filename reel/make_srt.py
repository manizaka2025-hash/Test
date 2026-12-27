"""Subtitles for the three-style showcase. usage: make_srt.py OUT.srt"""
import re,sys,os
t=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'make_reel.py')).read()
F=lambda s:round(s*30000/1001); sh=re.search(r'^SHOTS=\[(.*?)\]\s*$',t,re.S|re.M).group(1); SH=[];o=0
for a,b in re.findall(r'\(\s*(\d+\.\d+)\s*,\s*(\d+\.\d+)',sh): SH.append((F(float(a)),F(float(b)),o)); o+=F(float(b))-F(float(a))
def tl(s):
    f=s*30000/1001
    return next(o+f-a for a,b,o in SH if a-1<=f<b)*1001/30000
words=[(w.strip('"\''),tl(float(s))) for w,s in re.findall(r"""\(("[^"]+"|'[^']+'),(\d+\.\d+)\)""",re.search(r'^B=\[(.*?)\]\)\]',t,re.S|re.M).group(0))]
STARTS=['If',"it",'about','coaching','and+that+tells','You+and','and+that+is','that+you+want','have+better','maybe+in+their+business,','maybe+in+their+health','maybe+in+their+relationship','or+in','Ultimately,','help+people+have','of+life.']
cues=[];i=0;idx=[]
for s in STARTS:
    k=s.split('+')
    while [w for w,_ in words[i:i+len(k)]]!=k: i+=1
    idx.append(i); i+=1
idx=idx[:-1]+[len(words)]                                   # "of life." stays with the last cue
for a,b in zip(idx,idx[1:]): cues.append([words[a][1],' '.join(w for w,_ in words[a:b])])
ts=lambda s:'%02d:%02d:%02d,%03d'%(s//3600,s//60%60,s%60,round(s*1000)%1000); out=[];n=0
for off,end in((0,20.9),(657*1001/30000,20.5),(1301*1001/30000,20.9)):
    for j,(s,x) in enumerate(cues):
        n+=1; e=cues[j+1][0]-.04 if j+1<len(cues) else end; e=min(e,s+4); out.append(f'{n}\n{ts(off+max(s,0))} --> {ts(off+e)}\n{x}\n')
open(sys.argv[1],'w',encoding='utf-8').write('\n'.join(out)); print(n,'cues, longest',max(len(x) for _,x in cues))
