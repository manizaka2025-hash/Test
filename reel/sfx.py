"""Synthesised sound design mixed under the voice.
usage: sfx.py tv|whoosh IN.mp4 OUT.mp4"""
import sys,subprocess,json,numpy as np
SR=48000; FPS=30000/1001; kind,src,out=sys.argv[1:4]; R=np.random.default_rng(5)
voice=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',src,'-vn','-ac','2','-ar',str(SR),'-f','f32le','-'],stdout=-1,check=True).stdout,np.float32).reshape(-1,2)
N=len(voice); bed=np.zeros((N,2),np.float32); db=lambda d:10**(d/20)
def band(n,lo,hi):
    f=np.fft.rfftfreq(n,1/SR); X=np.fft.rfft(R.normal(0,1,n)); X*=1/(1+(lo/np.maximum(f,1))**6)*1/(1+(f/hi)**6); x=np.fft.irfft(X,n); return x/np.abs(x).max()
def add(x,t,g,pan=0):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    x=x[:N-i]; bed[i:i+len(x),0]+=x*db(g)*(1-max(0,pan)); bed[i:i+len(x),1]+=x*db(g)*(1+min(0,pan))
def static(d):
    n=int(d*SR); e=np.minimum(np.linspace(0,1,n)/.12,1)*np.linspace(1,0,n)**1.2; x=band(n,900,9000); cr=(R.random(n)>.9985)*R.normal(0,2.2,n); return (x+np.convolve(cr,np.exp(-np.arange(200)/30),'same'))*e
def tone(f0,f1,d,p=1): 
    n=int(d*SR); f=f0*(f1/f0)**(np.linspace(0,1,n)**p); return np.sin(2*np.pi*np.cumsum(f)/SR)
def click(): n=int(.05*SR); return band(n,300,6000)*np.exp(-np.arange(n)/220)
def thump(d=.32): n=int(d*SR); return tone(110,42,d)*np.exp(-np.arange(n)/(SR*.07))
def whoosh(d,peak=.55):
    n=int(d*SR); u=np.linspace(0,1,n); e=np.where(u<peak,(u/peak)**2.2,((1-u)/(1-peak))**1.6); a,b,c=band(n,150,900),band(n,700,3200),band(n,2500,9000); return (a*.6*(1-e*.5)+b*e+c*.35*e**2)*e
if kind=='tv':
    cuts=[31,80,154,174,210,223,250,311,368,387,419,451,476,508,546]; tv=[(0,31),(174,223),(250,311),(508,546)]
    add(click(),0,-9); add(thump(),.01,-11); add(static(.38),.02,-15); n=int(.5*SR); add(tone(900,7800,.5,.5)*np.linspace(1,0,n)**2,.02,-30)
    for i,c in enumerate(cuts): add(static(.21),(c-2)/FPS,-17,(-.25,.25)[i%2]); add(click(),c/FPS,-20)
    for a,b in tv:                                      # set hum + hiss while the TV picture is up
        n=int((b-a)/FPS*SR); t=np.arange(n)/SR; e=np.minimum(1,np.minimum(t,t[::-1])/.05); add((.6*np.sin(2*np.pi*60*t)+.35*np.sin(2*np.pi*120*t)+.35*band(n,2000,8000))*e,a/FPS,-33)
    end=(N/SR)-7/FPS; n=int(.26*SR); add(tone(5200,140,.26,.6)*np.linspace(1,0,n)**1.5,end-.01,-20); add(thump(),end,-12); add(click(),end+.02,-10); add(static(.18),end,-20)
else:
    ev=json.load(open(sys.argv[4]))
    for t,k in ev:
        if k=='cut': add(whoosh(.42),t-.23,-16); add(thump(.28),t,-19)
        else: add(whoosh(.24,.5),t-.05,-25,R.uniform(-.35,.35))
mix=(voice*db(-1)+bed).astype(np.float32)
af='loudnorm=I=-14:TP=-1.5:LRA=11'; inp=['-f','f32le','-ar',str(SR),'-ac','2','-i','-']
j=subprocess.run(['ffmpeg','-hide_banner',*inp,'-af',af+':print_format=json','-f','null','-'],input=mix.tobytes(),capture_output=True).stderr.decode(); m=json.loads(j[j.rindex('{'):j.rindex('}')+1])
af+=f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}"
subprocess.run(['ffmpeg','-v','error','-y','-i',src,*inp,'-map','0:v','-map','1:a','-c:v','copy','-af',af,'-ar',str(SR),'-c:a','aac','-b:a','256k','-movflags','+faststart',out],input=mix.tobytes(),check=True)
v=voice[np.abs(voice).max(1)>.02]; print('voice rms %.1f dB, bed rms %.1f dB'%(20*np.log10(np.sqrt((v**2).mean())),20*np.log10(np.sqrt((bed**2).mean()))))
