# Soft tap sounds at every touch in timing.json -> taps.wav
import json,sys,wave
import numpy as np
d=json.load(open(sys.argv[1]));R=48000;a=np.zeros(int(d['frames']/d['fps']*R)+R)
t=np.arange(int(.09*R))/R
tap=.30*np.sin(2*np.pi*(210*t-500*t*t))*np.exp(-t*60)+.10*np.sin(2*np.pi*1900*t)*np.exp(-t*260)
tap*=np.minimum(1,t/.0008)
for x in d['taps']: i=int(x*R);a[i:i+len(tap)]+=tap
a=a[:int(d['frames']/d['fps']*R)];w=wave.open(sys.argv[2],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.repeat(a[:,None],2,1).clip(-1,1)*32767).astype('<i2').tobytes())
