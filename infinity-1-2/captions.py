"""Word-highlight captions + HUD as ASS (burn-in) and SRT. usage: captions.py OUT_DIR"""
import sys, json, os, re, numpy as np
from decimal import Decimal
sys.argv, O = ["x"], sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import scene as s
T, E = s.T, s.E
SHOW = {4: "Cut the gap in half, | and you find 1.5", 5: "Cut again. | 1.25", 6: "Again. | 1.125", 0: "This is 1.", 1: "And this is 2.", 2: "The gap between them | looks small. | Almost empty.",
 7: "Every cut | opens a new gap. | And every gap | can be cut again.", 9: "So, zoom in. | A hundred times. | A thousand times. | A million times.", 10: "You never hit | the bottom. | There is always | another number inside.",
 11: "Some of those numbers | never end. | The square root of two | starts 1.414…", 12: "and its digits | run on forever, | never settling into | a repeating pattern.", 13: "Then, Georg Cantor | proved something | even stranger.",
 14: "Try to pair | every counting number, | 1, 2, 3, and so on, | with a number | in this gap.", 15: "You will always | leave some out.", 17: "So infinity is | not just out there, | at the end of | the number line.", 19: "Between 1, and 2."}
SPK = {"1.5": 9, "1.25": 13, "1.125": 16, "1.414…": 24, "1": 3, "2": 3, "3": 4, "1,": 5, "2,": 5, "3,": 6, "1.": 5, "2.": 5}
ts = lambda x, d: (f"{int(x//3600)}:{int(x//60%60):02d}:{x%60:05.2f}" if d == "." else f"{int(x//3600):02d}:{int(x//60%60):02d}:{int(x%60):02d},{int(round(x%1*1000))%1000:03d}")
ev, srt = [], []
for i, l in enumerate(s.VO["lines"]):
    ph = [p.split() for p in SHOW.get(i, l["text"]).split("|")]; w = lambda x: SPK.get(x, len(re.sub(r"\W", "", x))+1.2)+(3.5 if x[-1] in ".," and x not in SPK else 0)
    tot = sum(w(x) for p in ph for x in p); c = l["t0"]
    for pi, p in enumerate(ph):
        st = c; tw = []
        for x in p: d = w(x)/tot*(l["t1"]-l["t0"]); tw.append((c, c+d)); c += d
        end = c if pi < len(ph)-1 else min(c+.35, T[i+1] if i+1 < len(T) else 99)
        srt.append((st, end, " ".join(p)))
        for j, (a, b) in enumerate(tw):
            b = b if j < len(p)-1 else end; tx = " ".join((r"{\c&H3DBEFF&}"+x+r"{\c&HFFFFFF&}") if k == j else x for k, x in enumerate(p))
            ev.append((a, b, "Cap", (r"{\fscx92\fscy92\t(0,90,\fscx100\fscy100)}" if j == 0 else "")+tx))
# HUD: live zoom counter, sqrt(2) read-out, Cantor title
a = T[9]+.5
while a < T[11]-.45:
    m = 10**s.cam(a)[0]; v = f"{int(m):,}" if m >= 10 else f"{m:.1f}"; ev.append((a, a+1/15, "Hud", r"{\an4\pos(46,900)\fs28\c&HF0D04F&}ZOOM\N{\fs54\c&HFFFFFF&}×"+(v if m < 1e3 else f"{int(float(f'{m:.2g}')):,}"))); a += 1/15
kx = [(E[11]-2.0, 0), (E[11], 5), (T[12]+1, 7.6), (T[13], 21), (T[13]+1.2, 25)]; seq = "1."+s.S2[1:]; a = T[11]+2.0
while a < T[13]-.15:
    n = s.key(a, kx); d = seq[:max(0, int(n+.5)-0)] if a > kx[0][0] else ""; ev.append((a, a+1/15, "Hud", r"{\an9\pos(1030,150)\fs96\c&H3DBEFF&}√2{\c&HFFFFFF&}"+(r" =\N{\fs54}"+r"\N".join((d+("…" if len(d) > 4 else ""))[q:q+7] for q in range(0, len(d)+(len(d) > 4), 7)) if d else ""))); a += 1/15
ev.append((T[13]+.55, T[14]+1.5, "Hud", r"{\fad(250,250)\fs30\c&HF0D04F&}THE DIAGONAL ARGUMENT · 1891\N{\fs72\c&HFFFFFF&}Georg Cantor"))
ev.append((T[14]+1.6, T[15]-.9, "Hud", r"{\fad(250,250)\fs30\c&HF0D04F&}PAIR THEM UP\N{\fs56\c&HFFFFFF&}1, 2, 3 …  →  every number?"))
ev.append((T[15]-.8, T[17]-.6, "Hud", r"{\fad(250,250)\fs30\c&HF0D04F&}CHANGE ONE DIGIT IN EVERY ROW\N{\fs56\c&HFFFFFF&}A number not on the list"))
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter ExtraBold,74,&H00FFFFFF,&H00FFFFFF,&H00180C04,&H90000000,0,0,0,0,100,100,-1,0,1,6,3,2,60,60,290,1
Style: Hud,Inter ExtraBold,60,&H00FFFFFF,&H00FFFFFF,&H00180C04,&H90000000,0,0,0,0,100,100,1,0,1,4,2,8,60,60,130,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(f"{O}/cap.ass", "w").write(hdr+"".join(f"Dialogue: 0,{ts(a,'.')},{ts(b,'.')},{st},,0,0,0,,{x}\n" for a, b, st, x in ev))
open(f"{O}/captions.srt", "w").write("".join(f"{i+1}\n{ts(a,',')} --> {ts(b,',')}\n{x}\n\n" for i, (a, b, x) in enumerate(srt)))
