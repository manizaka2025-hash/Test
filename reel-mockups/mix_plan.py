"""One cue sheet for the mix-and-match reel, shared by picture (mix_plan.js) and sound (mix_v2_audio.py)."""
import json
LEN=[1,1,1,1,4,1,2,2,1,1,5,1,3,1,3,4,4,4,4,3,1,4,6,4,6,8]
# styles: torn fat ransom marker crt type dymo serif outline sticker film
X=[["Clean"],["cuts"],["make a"],["video"],["tidy."],["A"],["story"],["arc"],["makes"],["people"],["stay."],["I'm a"],
["content","strategist"],["and"],["video","editor"],["who shapes","footage"],["around","narrative","arcs"],["and viewer","psychology:"],
["how to","open,"],["when to","build"],["tension"],[],["and where","to pay","it off."],["Would you","like a few","ideas"],["on how I'd","approach","one of your","videos?"],[]]
FIRST={0:['type'],1:['torn'],2:['marker'],3:['crt'],4:['ransom'],5:['serif'],6:['fat'],7:['outline'],8:['dymo'],9:['ransom'],10:['fat'],11:['sticker'],12:['torn','ransom'],13:['serif'],14:['film','fat'],
15:['marker','type','film'],16:['serif','torn','outline'],17:['type','sticker','ransom'],18:['dymo','fat','torn'],19:['marker','type','ransom'],20:['torn'],22:['torn','type','fat','marker','ransom','fat'],23:['serif','torn','marker','type','dymo','fat'],24:['type','torn','marker','fat','dymo','serif','torn','ransom']}
CYC=['torn','fat','marker','crt','serif','type','sticker','dymo','outline','film','ransom']
BG={0:[9],1:[3],2:[1],3:[10],4:[0,4],5:[7],6:[8],7:[4],8:[5],9:[1],10:[2,5,4,1,8],11:[3],12:[0,1],13:[6],14:[6,5],15:[4,2],16:[8,1],17:[5,0],18:[9,7],19:[4,1],20:[3],22:[7,7,7],23:[8,0],24:[2,1,4],25:[5,5,5,5]}
plan=[];s=0
for i,rows in enumerate(X):
    L=LEN[i];ws=[];fs=FIRST.get(i,[])
    for y,row in enumerate(rows):
        for w in ([row] if len(rows)==1 else row.split(' ')): ws.append([w,y,fs[len(ws)]])
    step=0 if len(ws)<2 else min(.25,.34*L/len(ws)); enter=[round(j*step,3) for j in range(len(ws))]
    if i==18: enter=[0,.25,1.5]
    sw=[];cur=[w[2] for w in ws]
    if i not in(4,10) and ws:                                         # from then on, one word changes its clothes on each beat
        for b in range(max(1,int(enter[-1])+1),L):
            j=(b*2+i)%len(ws);c=CYC[(b*4+i*3+j)%11]
            while c in cur: c=CYC[(CYC.index(c)+1)%11]
            cur[j]=c;sw.append([b,j,c])
    plan.append(dict(s=s,e=s+L,words=ws,enter=enter,swaps=sw,bg=BG.get(i,[1])));s+=L
if __name__=='__main__': open('mix_plan.js','w').write('const PLAN='+json.dumps(plan)+';\n');print(s,sum(len(p['swaps']) for p in plan),'swaps')
