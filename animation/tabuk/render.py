"""render.py still OUT.png T... | render.py seg OUT.mp4 START END (frames)"""
import sys,subprocess,time
from shots import *
from timeline import FPS
buf=np.zeros((H,W,4),np.uint8); S=wrap_np(buf)
if sys.argv[1]=="still":
    for T in sys.argv[3:]:
        frame(S,buf,float(T),0); t1=time.time(); frame(S,buf,float(T)+1/24,1); print(T,"%.0fms"%((time.time()-t1)*1000)); S.makeImageSnapshot().save(sys.argv[2]%float(T))
else:
    a,b=int(sys.argv[3]),int(sys.argv[4])
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264","-preset","veryfast","-crf","17","-threads","1","-g","48","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",sys.argv[2]],stdin=subprocess.PIPE)
    t=time.time()
    for n in range(a,b):
        frame(S,buf,n/FPS,n); p.stdin.write(buf.tobytes())
        if (n-a)%50==49: print(n-a+1,b-a,"%.0f ms/f"%((time.time()-t)*1000/(n-a+1)),flush=True)
    p.stdin.close(); sys.exit(p.wait())
