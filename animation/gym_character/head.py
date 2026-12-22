from mhlib import *
SHAPE={ # identity
 'macrodetails/caucasian-male-young':.6,'macrodetails/african-male-young':.2,'macrodetails/asian-male-young':.2,
 'macrodetails/universal-male-young-averagemuscle-averageweight':1.,
 'head/head-age-decr':.5,'head/head-oval':.4,'chin/chin-width-decr':.1,'chin/chin-prominent-incr':.35,'chin/chin-jaw-drop-decr':.3,
 'nose/nose-scale-horiz-decr':.3,'nose/nose-hump-decr':.5,'nose/nose-point-up':.35,'nose/nose-width2-decr':.3,
 'mouth/mouth-scale-vert-decr':.15,'mouth/mouth-scale-horiz-incr':.1,'neck/neck-scale-horiz-decr':.3,
 'ears/l-ear-scale-incr':.5,'ears/r-ear-scale-incr':.5,'ears/l-ear-shape-round':.4,'ears/r-ear-shape-round':.4}
EXPR=['eye-left-closure','eye-right-closure','eye-left-opened-up','eye-right-opened-up','eye-left-slit','eye-right-slit','eyebrows-left-down','eyebrows-right-down','eyebrows-left-inner-up','eyebrows-right-inner-up','eyebrows-left-up','eyebrows-right-up',
 'mouth-corner-puller','mouth-compression','mouth-depression','mouth-elevation','mouth-open','nose-left-dilatation','nose-right-dilatation','mouth-retraction']
def build():
    V,F=load_obj()
    for k,w in SHAPE.items(): V=V+w*tgt(k)
    E={k:tgt('expression/units/caucasian/'+k) for k in EXPR}
    eyeidx={s:np.unique(np.concatenate(F['helper-%s-eye'%s])) for s in 'lr'}
    C={}; Rr={}
    for s in 'lr':
        p=V[eyeidx[s]];C[s]=(p.max(0)+p.min(0))/2;Rr[s]=(p.max(0)-p.min(0))[1]/2
    return V,F,E,C,Rr
if __name__=='__main__':
    V,F,E,C,Rr=build();print(C,Rr)
    b=np.unique(np.concatenate(F['body']));h=b[V[b,1]>6];print(V[h].min(0),V[h].max(0))
    for k,d in E.items(): print(k,np.abs(d).max().round(3))
