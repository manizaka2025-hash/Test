"""Cue sheet for the typewriter reel: when every key lands. Shared by picture (type_plan.js) and sound."""
import json
END=43
L=[];y=0.                                     # lines: text, pitch, sheet position, start beat, beats per key, red, kind
def line(t,b,dt=.25,pitch=.8,gap=1.2,red=0,kind='type'):
    global y; y+=gap; L.append(dict(t=t,b=b,dt=dt,p=pitch,y=round(y,3),r=red,k=kind))
line('3 2 1',0,.5,1.02,0)
line("I'M",3,.25,.5,8);line('ABDUL',4,.25,.8,1.25);line('REHMAN',6,.25,.8);line('ZAKA',8,.25,.8)
def art(rows,b,red=0,p=.2,g=.29):
    for i,r in enumerate(rows): line(r,b+i*.125,.125/len(r),p,8 if i==0 else g,red,'art')
bars=''.join(c*3 for c in '#X%+=:.')
art([bars]*6,10.0);line('VIDEO',11,.25,.62,1.25);line('EDITOR',13,.25,.62,.98)
A=[1,2,1,3,4,2,5,6,3,6,5,2,4,6,3,5,2,3,1,2,1]
art([''.join('|' if a>=abs(2*k-5)/1.0 else ' ' for a in A) for k in range(6)],15.5);line('AUDIO',16.5,.25,.62,1.25);line('EDITOR',18.5,.25,.62,.98)
art(['      . - - - - .    ','    /         / |    ','  . - - - - .   |    ','  |         |   .    ','  |         | /      ','  . - - - - .        '],20.75);line('MOTION',21.75,.25,.62,1.25);line('DESIGNER',23.75,.25,.62,.98)
art(['  ooooo  ',' ooooooo ','ooooooooo','ooooooooo',' ooooooo ','  ooooo  '],26.25,1,.27,.39);line('ON AIR',27,.25,.8,1.4,1)
line('ABDUL',33,0,.8,9,0,'slam');line('REHMAN',33.5,0,.8,1.2,0,'slam');line('ZAKA',34,0,.8,1.2,1,'slam')
line('Video. Audio. Motion.',35,.1,.225,.62);line('@abdulrehman.zaka',37.5,.1,.278,.56)
CUTS=[29,29.5,30,30.5,31,31.25,31.5,31.75,32,32.25,32.5]; GAP=32.75
hits=[]                                       # b, line, col, char
for i,l in enumerate(L):
    if l['k']=='slam': hits.append([l['b'],i,0,'*'])
    elif l['k']=='type': hits+=[[round(l['b']+j*l['dt'],4),i,j,c] for j,c in enumerate(l['t']) if c!=' ']
if __name__=='__main__': open('type_plan.js','w').write('const TW='+json.dumps(dict(L=L,hits=hits,cuts=CUTS,gap=GAP,end=END))+';\n');print(len(hits),'keys',END*60/112.5,'s')
