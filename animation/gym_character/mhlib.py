import numpy as np, gzip, os
R=os.environ.get('MPFB2_DATA','mpfb2/').rstrip('/')+'/'   # MakeHuman CC0 data folder, see README
def load_obj():
    V=[];F={};g=None;UV=[];
    for l in open(R+'3dobjs/base.obj'):
        if l.startswith('v '):V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '):g=l.split()[1]
        elif l.startswith('f '):F.setdefault(g,[]).append([int(t.split('/')[0])-1 for t in l.split()[1:]])
    return np.array(V),F
def tgt(name,n=19158):
    d=np.zeros((n,3))
    for l in gzip.open(R+'targets/'+name+'.target.gz','rt'):
        if l[0]=='#' or not l.strip():continue
        a=l.split();d[int(a[0])]=[float(x) for x in a[1:4]]
    return d
def conv(v): return np.stack([v[...,0],-v[...,2],v[...,1]],-1)
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
