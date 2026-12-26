"""Before/after comparison: raw footage (same cuts, in sync) beside a finished reel.
usage: before_after.py SOURCE.mp4 EDIT.mp4 make_reel.py|make_luxury.py light|dark OUT.mp4"""
import sys,re,os,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
src,edit,script,theme,out=sys.argv[1:]; HERE=os.path.dirname(os.path.abspath(__file__))
F=lambda s:int(round(s*30000/1001))
# shot list (source in/out) comes straight from the script that cut the reel
t=open(os.path.join(HERE,script)).read(); m=re.search(r'^(?:SHOTS|SH)=\[(.*?)\]\s*$',t,re.S|re.M).group(1)
SH=[(F(float(x)),F(float(y))) for x,y in re.findall(r'\(\s*(\d+\.\d+)\s*,\s*(\d+\.\d+)',m)]; N=sum(e-s for s,e in SH)
have=int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',edit],stdout=-1,text=True).stdout.strip().strip(','))
assert 0<=have-N<=20,f'raw cut is {N} frames, edit is {have}'   # the luxury edit holds its last scene for 20 frames
hold=have-N; N=have
# layout measured from the reference (1080x1920), moved 45 px down so both labels clear the top margin
W,H=1080,1920; BX,BY,BW,BH,BR=24,664,370,656,26; AX,AY,AW,AH,AR=436,444,616,1094,38
bg,ink,sh=((238,238,238),(0,0,0),105) if theme=='light' else ((13,14,18),(255,255,255),190)
def rr(size,r,k=4):
    m=Image.new('L',(size[0]*k,size[1]*k)); ImageDraw.Draw(m).rounded_rectangle((0,0,size[0]*k-1,size[1]*k-1),r*k,fill=255); return m.resize(size,Image.LANCZOS)
im=Image.new('RGB',(W,H),bg)
for x,y,w,h,r in((BX,BY,BW,BH,BR),(AX,AY,AW,AH,AR)):
    s=Image.new('L',(W,H)); s.paste(rr((w,h),r).point(lambda v:v*sh//255),(x,y+18)); im.paste((0,0,0),(0,0),s.filter(ImageFilter.GaussianBlur(24)))
    if theme=='dark': im.paste((52,53,58),(x-2,y-2),rr((w+4,h+4),r+2))      # hairline so dark shots keep an edge
def label(txt,cx,base,cap):
    f=ImageFont.truetype(HERE+'/assets/fonts/Inter-ExtraBold.ttf',400); size=cap/((-f.getbbox('B',anchor='ls')[1])/400); k=4
    f=ImageFont.truetype(HERE+'/assets/fonts/Inter-ExtraBold.ttf',int(size*k)); tr=-.035*size*k; w=sum(f.getlength(c)+tr for c in txt)-tr
    m=Image.new('L',(W*k,int(cap*2*k))); d=ImageDraw.Draw(m); x=cx*k-w/2
    for c in txt: d.text((x,cap*1.5*k),c,font=f,fill=255,anchor='ls'); x+=f.getlength(c)+tr
    m=m.resize((W,int(cap*2)),Image.LANCZOS); im.paste(ink,(0,int(base-cap*1.5)),m)
label('Before',BX+BW/2,BY-40,70); label('After',AX+AW/2,AY-50,97)
tmp=out+'.tmp'; os.makedirs(tmp,exist_ok=True); im.save(tmp+'/bg.png'); rr((BW,BH),BR).save(tmp+'/b.png'); rr((AW,AH),AR).save(tmp+'/a.png')
n=len(SH); fc=f'[0:v]split={n}'+''.join(f'[s{i}]' for i in range(n))+';'
fc+=''.join(f'[s{i}]trim=start_frame={s}:end_frame={e},setpts=PTS-STARTPTS[t{i}];' for i,(s,e) in enumerate(SH))+''.join(f'[t{i}]' for i in range(n))+f'concat=n={n}:v=1:a=0,setpts=N/(30000/1001)/TB,fps=30000/1001,tpad=stop_mode=clone:stop={hold},crop=608:1078:656:0,scale={BW}:{BH}:flags=lanczos,format=yuv444p[r];'
fc+=f'[1:v]setpts=N/(30000/1001)/TB,scale={AW}:{AH}:flags=lanczos,format=yuv444p[e];[3:v]format=gray[mb];[4:v]format=gray[ma];[r][mb]alphamerge[rb];[e][ma]alphamerge[ea];'
fc+=f'[2:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv444p[bg];[bg][rb]overlay={BX}:{BY}:format=yuv444:shortest=1[x];[x][ea]overlay={AX}:{AY}:format=yuv444:shortest=1,format=yuv420p[v]'
R=['-loop','1','-framerate','30000/1001']
subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-i',edit,*R,'-i',tmp+'/bg.png',*R,'-i',tmp+'/b.png',*R,'-i',tmp+'/a.png','-filter_complex',fc,'-map','[v]','-map','1:a','-frames:v',str(N),
 '-c:v','libx264','-preset','medium','-profile:v','high','-level','4.0','-crf','18','-maxrate','5400k','-bufsize','8M','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','160k','-movflags','+faststart',out],check=True)
for f in os.listdir(tmp): os.remove(tmp+'/'+f)
os.rmdir(tmp); print(out,N,'frames')
