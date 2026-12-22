from head import *
import head
EYE_S=1.2; SHIFT=.0
for s in 'lr':
    SHAPE.update({f'eyes/{s}-eye-scale-incr':1.7,f'eyes/{s}-eye-height2-incr':.45,f'eyes/{s}-eye-height1-incr':.3,f'eyes/{s}-eye-height3-incr':.5,f'eyes/{s}-eye-bag-decr':.8,f'eyes/{s}-eye-trans-out':.35,
      f'cheek/{s}-cheek-volume-incr':.15,f'cheek/{s}-cheek-bones-incr':.2,f'eyes/{s}-eye-corner1-up':.2})
SHAPE.update({'head/head-age-decr':1.,'head/head-scale-horiz-incr':.45,'head/head-scale-vert-decr':.0,'head/head-oval':.0,'head/head-invertedtriangular':.2,'head/head-square':.25,'head/head-fat-decr':.2,
 'chin/chin-width-decr':.0,'chin/chin-prominent-incr':.6,'chin/chin-bones-incr':.5,'chin/chin-height-incr':.45,'chin/chin-jaw-drop-incr':.25,'chin/chin-triangle':.2,
 'nose/nose-scale-horiz-decr':.1,'nose/nose-scale-depth-incr':.6,'nose/nose-hump-decr':1.,'nose/nose-point-up':.35,'nose/nose-volume-incr':.5,'nose/nose-point-width-incr':.7,'nose/nose-width2-incr':.2,'nose/nose-greek-incr':.35,'nose/nose-curve-concave':.1,'nose/nose-trans-up':.15,'nose/nose-base-up':.2,'mouth/mouth-trans-out':0,'mouth/mouth-trans-forward':.1,'mouth/mouth-trans-down':.0,
 'eyebrows/eyebrows-trans-backward':.7,'eyebrows/eyebrows-trans-up':.3,'mouth/mouth-scale-vert-decr':.0,'mouth/mouth-scale-horiz-incr':.0,'mouth/mouth-upperlip-volume-decr':.3,'mouth/mouth-trans-in':0,
 'forehead/forehead-trans-forward':.4})
def fr(C,Rr): return {s:C[s]+np.array([0,0,Rr[s]*.9]) for s in 'lr'}
def warp(v,C,Rr):
    v=v.copy(); P=fr(C,Rr)
    for s in 'lr':
        d=v-P[s]; r=np.linalg.norm(d,axis=1)
        v=P[s]+d*(1+(EYE_S-1)*(1-ss(.20,.55,r)))[:,None]
    return v
def styled():
    V,F,E,C,Rr=build()
    B=warp(V,C,Rr); K={k:warp(V+d,C,Rr)-B for k,d in E.items()}
    P=fr(C,Rr); C2={s:P[s]+(C[s]-P[s])*EYE_S for s in 'lr'}
    R2={s:Rr[s]*EYE_S*1.13 for s in 'lr'}
    for s in 'lr': C2[s]=C2[s]-np.array([0,0,R2[s]-Rr[s]*EYE_S-.012])
    return B,F,K,C2,R2
if __name__=='__main__':
    B,F,K,C,Rr=styled();print(C,Rr)
    u=np.unique(np.concatenate(F['body']));u=u[(abs(B[u,0])<.004)&(B[u,2]>1.1)&(B[u,1]>6.9)]
    for i in u[np.argsort(-B[u,1])]:print(i,B[i].round(3))
