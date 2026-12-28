"""Titan One (SIL OFL) outlines -> three.js typeface JSON."""
import json
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import decomposeQuadraticSegment
f=TTFont('fonts/titan-one.woff2');gs=f.getGlyphSet();cm=f.getBestCmap();G={}
for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz.,:?!'@&+_ ":
    if ord(c) not in cm: print('no glyph',c);continue
    p=DecomposingRecordingPen(gs);gs[cm[ord(c)]].draw(p);o=[]
    for op,a in p.value:
        if op=='moveTo': o+=['m',*a[0]]
        elif op=='lineTo': o+=['l',*a[0]]
        elif op=='curveTo': o+=['b',*a[2],*a[0],*a[1]]
        elif op=='qCurveTo':
            if a[-1] is None: q=a[:-1];m=((q[-1][0]+q[0][0])/2,(q[-1][1]+q[0][1])/2);o+=['m',*m];a=(*q,m)   # contour with no on-curve point
            for ct,e in decomposeQuadraticSegment(a): o+=['q',*e,*ct]
    G[c]=dict(ha=gs[cm[ord(c)]].width,o=' '.join(str(round(x,1)) if not isinstance(x,str) else x for x in o))
h=f['hhea'];json.dump(dict(glyphs=G,familyName='Titan One',ascender=h.ascent,descender=h.descent,underlinePosition=0,underlineThickness=0,boundingBox=dict(xMin=0,yMin=h.descent,xMax=1000,yMax=h.ascent),resolution=f['head'].unitsPerEm),open('three-src/titan.json','w'))
