"""grade all frames in parallel and pipe to ffmpeg:  encode.py frames_dir W H audio out.mp4 [first last]"""
import sys,subprocess,functools
from multiprocessing import Pool
import cv2;cv2.setNumThreads(1)
from grade import grade
def one(f,d,W,H):return grade(f'{d}/{f:04d}.f16',f,W,H).tobytes()
if __name__=='__main__':
    d,W,H,a,o=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5];f0,f1=(int(sys.argv[6]),int(sys.argv[7])) if len(sys.argv)>7 else (0,431)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-ss',str(f0/24),'-i',a,'-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',o],stdin=subprocess.PIPE)
    with Pool(4) as q:
        for b in q.imap(functools.partial(one,d=d,W=W,H=H),range(f0,f1+1),chunksize=2):p.stdin.write(b)
    p.stdin.close();sys.exit(p.wait())
