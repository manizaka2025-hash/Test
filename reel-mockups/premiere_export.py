"""Layers -> Premiere timeline (Final Cut Pro 7 XML). usage: LAYERS=x.pkl face_audio.py broadcast_clean ; render_layers.js DIR/media ; premiere_export.py x.pkl DIR"""
import sys,site,pickle,os,re,subprocess,uuid;sys.path.append(site.getusersitepackages())
import numpy as np
from scipy.signal import resample_poly
from xml.sax.saxutils import escape
L=pickle.load(open(sys.argv[1],'rb'));D=sys.argv[2];M=D+'/media';SR=44100;SPF=735;OUT=48000;VOL=.74;TOTAL=1248;INTRO=672
def save(name,x):                                                          # x at 44.1k, starts on a frame
    n=int(np.ceil(len(x)/SPF));x=np.concatenate([x*VOL,np.zeros((n*SPF-len(x),2))]);y=resample_poly(x,160,147,axis=0)[:n*800]
    subprocess.run(['ffmpeg','-v','error','-y','-f','f64le','-ar',str(OUT),'-ac','2','-i','-','-c:a','pcm_s24le',f'{M}/{name}'],input=y.astype('<f8').tobytes(),check=True);return n,y
G=L['G1']*L['GM'];groups={}
for tag,i,x,mul in L['EV']: groups.setdefault(tag if tag.startswith('click') else f'{tag}@{i}',[]).append((i,x*mul*(L['GM'] if mul!=1 else G)))
LAND=['back hair','side hair','ear','face'];A={k:[] for k in('Marble clicks','Whooshes','Transition','Impacts','Clip original sound','Opening music','Reel music + SFX')};ref=np.zeros((TOTAL*800+OUT*4,2))
def place(track,name,label,f0,x,vol=1):
    n,y=save(name,x);n=min(n,TOTAL-f0);A[track].append((name,label,f0,n));ref[f0*800:f0*800+n*800]+=y[:n*800]
nW=nI=0
for tag,parts in sorted(groups.items(),key=lambda z:min(p[0] for p in z[1])):
    a=min(p[0] for p in parts);b=max(p[0]+len(p[1]) for p in parts);buf=np.zeros((b-a,2))
    for i,x in parts: buf[i-a:i-a+len(x)]+=x
    if tag.startswith('click'):
        q=int(tag[5:]);f0=38+23*q;k=f0*SPF-a;buf=buf[max(0,k-0):] if k>0 else np.concatenate([np.zeros((-k,2)),buf]);buf[:60]*=np.linspace(0,1,60)[:,None];buf=buf[:22*SPF].copy();buf[-800:]*=np.linspace(1,0,800)[:,None]
        s=f'click_{q+1:02d}'+('_LOCK_'+LAND[q-23].replace(' ','_') if q>=23 else '')+'.wav';place('Marble clicks',s,s[:-4],f0,buf);continue
    f0=a//SPF;buf=np.concatenate([np.zeros((a-f0*SPF,2)),buf]);kind=tag.split('@')[0]
    if kind in('airy','soft'): nW+=1;place('Whooshes',f'whoosh_{nW:02d}.wav',f'whoosh {nW}',f0,buf)
    elif kind in('static','riser'): place('Transition',f'{kind}.wav',kind,f0,buf)
    else: nI+=1;place('Impacts',f'impact_{nI:02d}_{kind}.wav',f'impact {nI}',f0,buf)
place('Clip original sound','clip_original_sound_2x.wav','clip original sound',0,L['CLIP']);place('Opening music','opening_music.wav','opening music',0,L['BED'][:INTRO*SPF]);place('Reel music + SFX','reel_music_sfx.wav','reel music + SFX',INTRO,L['BASE'])
# keep the summed timeline under -1 dB without changing the balance
pk=np.abs(ref).max();print('sum peak',pk.round(2));np.save(D+'/sum.npy',ref[:TOTAL*800])
# split overlapping clips onto a second track
def lanes(c):
    o=[]
    for k in sorted(c,key=lambda z:z[2]):
        for l in o:
            if l[-1][2]+l[-1][3]<=k[2]: l.append(k);break
        else: o.append([k])
    return o
V=[('3D clip / background',[('01_3d_clip_2x_speed.mp4','3D clip (2x speed)',0,672,726),('02_broadcast_background.mp4','Broadcast reel (no head)',672,576,576)]),('Static transition',[('03_static_transition_ALPHA.mov','Static transition',655,17,17)]),('3D head',[('04_3d_head_ALPHA.mov','3D head',655,241,241)])]
R='<rate><timebase>60</timebase><ntsc>FALSE</ntsc></rate>';fid={};X=[];cid=0
def file(name,dur,video):
    if name in fid: return f'<file id="{fid[name]}"/>'
    fid[name]=f'file-{len(fid)+1}';m=f'<video><samplecharacteristics>{R}<width>1080</width><height>1920</height><anamorphic>FALSE</anamorphic><pixelaspectratio>square</pixelaspectratio><fielddominance>none</fielddominance></samplecharacteristics></video>' if video else '<audio><samplecharacteristics><depth>24</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>2</channelcount></audio>'
    return f'<file id="{fid[name]}"><name>{name}</name><pathurl>file://localhost/C%3a/Broadcast_reel_Premiere/media/{name}</pathurl>{R}<duration>{dur}</duration><timecode>{R}<string>00:00:00:00</string><frame>0</frame><displayformat>NDF</displayformat></timecode><media>{m}</media></file>'
def vclip(n,label,s,d,full):
    global cid;cid+=1;al='straight' if 'ALPHA' in n else 'none'
    return f'<clipitem id="clipitem-{cid}"><masterclipid>master-{n}</masterclipid><name>{escape(label)}</name><enabled>TRUE</enabled><duration>{full}</duration>{R}<start>{s}</start><end>{s+d}</end><in>0</in><out>{d}</out><alphatype>{al}</alphatype><pixelaspectratio>square</pixelaspectratio><anamorphic>FALSE</anamorphic>{file(n,full,True)}</clipitem>'
vt=''.join('<track>'+''.join(vclip(*c) for c in cl)+'<enabled>TRUE</enabled><locked>FALSE</locked></track>' for _,cl in V);at='';ti=0;order=[]
for tr,cl in A.items():
    for lane in lanes(cl):
        ids=[(cid+2*k+1,cid+2*k+2) for k in range(len(lane))];cid+=2*len(lane);order.append((tr,len(lane)))
        for ch in(0,1):
            at+=f'<track currentExplodedTrackIndex="{ch}" totalExplodedTrackCount="2" premiereTrackType="Stereo">'
            for k,(n,label,s,d) in enumerate(lane):
                ln=''.join(f'<link><linkclipref>clipitem-{ids[k][z]}</linkclipref><mediatype>audio</mediatype><trackindex>{ti*2+z+1}</trackindex><clipindex>{k+1}</clipindex><groupindex>1</groupindex></link>' for z in(0,1))
                at+=f'<clipitem id="clipitem-{ids[k][ch]}" premiereChannelType="stereo"><masterclipid>master-{n}</masterclipid><name>{escape(label)}</name><enabled>TRUE</enabled><duration>{d}</duration>{R}<start>{s}</start><end>{s+d}</end><in>0</in><out>{d}</out>{file(n,d,False)}<sourcetrack><mediatype>audio</mediatype><trackindex>{ch+1}</trackindex></sourcetrack>{ln}</clipitem>'
            at+=f'<enabled>TRUE</enabled><locked>FALSE</locked><outputchannelindex>{ch+1}</outputchannelindex></track>'
        ti+=1
mk=[(568-1,'Back hair locks'),(591-1,'Side hair locks'),(614-1,'Ear locks'),(637-1,'Face locks'),(672,'Countdown 3-2-1'),(768,"I'm Abdul Rehman Zaka"),(896,'Head leaves, usual video')]
mx=''.join(f'<marker><comment></comment><name>{escape(n)}</name><in>{f}</in><out>-1</out></marker>' for f,n in mk)
xml=f'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="4"><sequence id="sequence-1"><uuid>{uuid.uuid4()}</uuid><duration>{TOTAL}</duration>{R}<name>Broadcast reel - 3D head</name><media><video><format><samplecharacteristics>{R}<width>1080</width><height>1920</height><anamorphic>FALSE</anamorphic><pixelaspectratio>square</pixelaspectratio><fielddominance>none</fielddominance><colordepth>24</colordepth></samplecharacteristics></format>{vt}</video><audio><numOutputChannels>2</numOutputChannels><format><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics></format><outputs><group><index>1</index><numchannels>1</numchannels><downmix>0</downmix><channel><index>1</index></channel></group><group><index>2</index><numchannels>1</numchannels><downmix>0</downmix><channel><index>2</index></channel></group></outputs>{at}</audio></media><timecode>{R}<string>00:00:00:00</string><frame>0</frame><displayformat>NDF</displayformat></timecode>{mx}</sequence></xmeml>'
open(D+'/Broadcast_reel_3D_head.xml','w').write(xml);print('audio tracks',[(f'A{q+1}',*o) for q,o in enumerate(order)])
