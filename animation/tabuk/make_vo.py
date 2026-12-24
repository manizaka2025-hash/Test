"""Render every line with Kokoro (dry, 24k) -> work/vo/<id>.wav + ASR check.  usage: make_vo.py WORK [shard n]"""
import sys,re,os,numpy as np,soundfile as sf,onnxruntime as ort
from script import *
from kokoro_onnx import Kokoro
W=sys.argv[1]; sh,n=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,1)
only=set(sys.argv[4].split(",")) if len(sys.argv)>4 else None
o=ort.SessionOptions(); o.intra_op_num_threads=1; o.inter_op_num_threads=1
K=Kokoro.from_session(ort.InferenceSession(W+"/models/kokoro-v1.0.onnx",o,providers=["CPUExecutionProvider"]),W+"/models/voices-v1.0.bin")
os.makedirs(W+"/vo",exist_ok=True)
MIS=[("eɪ","A"),("aɪ","I"),("aʊ","W"),("ɔɪ","Y"),("əʊ","Q"),("oʊ","O"),("dʒ","ʤ"),("tʃ","ʧ"),("ɐ","ə")]
# light Arabic colouring: tapped r, pure long vowels, open 'a' for strut
AR=[("ɚ","əɾ"),("ɜːɹ","ɛɾ"),("ɜː","ɛɾ"),("Q","oː"),("O","oː"),("A","eː"),("ɹ","ɾ"),("ʌ","a"),("æ","a"),("ɒ","ɔ")]
pat=re.compile("("+"|".join(sorted(map(re.escape,NAMES),key=len,reverse=True))+")")
def phon(t,acc):
    out=""
    for s in pat.split(t):
        if s in NAMES: out+=" "+NAMES[s]
        elif s.strip():
            p=K.tokenizer.phonemize(s,"en-us" if acc=="us" else "en-gb").strip()
            for a,b in MIS: p=p.replace(a,b)
            out+=("" if s[0] in ".,!?:;" else " ")+p
    if acc=="ar":
        for a,b in AR: out=out.replace(a,b)
    return out.strip()
def trim(a,th=.006):
    i=np.where(np.abs(a)>th*np.abs(a).max()*3)[0]; return a[max(0,i[0]-480):i[-1]+2400]
import sherpa_onnx
b=W+"/asr/sherpa-onnx-whisper-base.en/base.en-"
asr=sherpa_onnx.OfflineRecognizer.from_whisper(b+"encoder.int8.onnx",b+"decoder.int8.onnx",b+"tokens.txt",num_threads=1)
L=[l for s in SCENES for l in s[3] if not only or l[0] in only][sh::n]
for id,sp,t,_ in L:
    c=CAST[sp]; st=sum(w*K.get_voice_style(v) for v,w in c["v"].items())
    a,sr=K.create(phon(t,c["acc"]),voice=st.astype(np.float32),speed=c["speed"],is_phonemes=True)
    a=trim(np.asarray(a).squeeze()); sf.write(f"{W}/vo/{id}.wav",a,sr)
    s=asr.create_stream(); s.accept_waveform(sr,a); asr.decode_stream(s)
    print(f"{id} {sp} {len(a)/sr:.1f}s | {s.result.text.strip()}",flush=True)
