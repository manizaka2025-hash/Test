"""The nine scenes. Each returns (layers, camera) at global time t (seconds). Positions are screen px from centre."""
import math, numpy as np
from engine import *
from textures import APT_WIN
T = {}                                   # textures, filled by render.py
END = 50.07
SHOTS = [30.12+.19*i for i in range(6)]
HITS = [(7.0, 10), (8.55, 14), (9.1, 10), (13.35, 14), (14.95, 8), (17.95, 22), (18.13, 16), (20.42, 26), (22.1, 10), (25.0, 14), (26.05, 18),
        (31.8, 12), (37.4, 14), (38.95, 24), (40.0, 14), (40.9, 20), (42.95, 16), (45.0, 26)]+[(s, 30) for s in SHOTS]
def shake(t):
    x = y = r = 0.
    for h, a in HITS:
        u = t-h
        if 0 <= u < .5: k = a*math.exp(-u*9); x += k*math.sin(u*71+h); y += k*math.cos(u*83+h*2); r += k*.03*math.sin(u*60+h)
    return x+4*math.sin(t*1.1)+2*math.sin(t*2.7), y+4*math.sin(t*.9+1)+2*math.sin(t*2.3), r+.25*math.sin(t*.7)
def cam(t, x=0, y=0, z=0, roll=0, yaw=0, pitch=0, focus=0, dof=1., sh=1.):
    a, b, c = shake(t); return Cam(x+a*sh, y+b*sh, z, roll+c*sh, yaw, pitch, focus, dof)
def dive(t, c, target, d_end, e):
    """push camera c toward world point target until d_end px away; exponential so the zoom speed feels constant"""
    X, Y, Z = target; d0 = Z-(c.z-F); d = d0*(d_end/d0)**e; q = (d/d0)*(1-e)
    return Cam(X-(X-c.x)*q, Y-(Y-c.y)*q, Z-d+F, math.degrees(math.asin(np.clip(c.R[1, 0], -1, 1)))*(1-e), 0, 0, lerp(c.focus, Z, min(1, e*3)), c.dof*(1-min(1, e*2)))
def world(x, y, z): k = (F+z)/F; return x*k, y*k, z
class S(list):
    def __init__(s, base): s.n = base
    def add(me, tex, x, y, z=0, w=None, **k): me.n += 1; me.append(Layer(T[tex], x, y, z, w, id=me.n, **k)); return me[-1]
    def slam(s, t, t0, tex, x, y, z=0, w=None, r=0, d=.2, big=2.2, spin=14, op2=1., **k):
        """drops in from near the lens"""
        if t < t0: s.n += 1; return
        u = prog(t, t0, t0+d); return s.add(tex, x, y, z, w, s=lerp(big, 1, out(u)), r=r+spin*(1-out(u)), op=min(1, u*3)*op2, **k)
    def slide(s, t, t0, tex, x, y, z, w, dx=0, dy=0, r=0, d=.5, **k):
        if t < t0: s.n += 1; return
        u = back(prog(t, t0, t0+d)); return s.add(tex, x+dx*(1-u), y+dy*(1-u), z, w, r=r+(1-u)*9, **k)
def snow(s, t, n=60, seed=1, z0=-900, z1=1400, op=.85, wind=60):
    q = np.random.RandomState(seed)
    for i in range(n):
        z = q.uniform(z0, z1); a, b, sp, sz, ph = q.uniform(-800, 800), q.uniform(0, 2200), q.uniform(170, 330), q.uniform(6, 15), q.uniform(0, 6)
        x = (a+wind*t+30*math.sin(t*1.3+ph)+900) % 1800-900; y = (b+sp*t) % 2200-1100
        s.add("flake", x, y, z, sz*(1.5 if z < -300 else 1), op=op, boil=False)

def s1(t):
    s = S(100); s.add("bg_cream", 0, 0, 3000, 2300, boil=False); s.add("sun", 170, -300, 2600, 780, boil=False)
    s.add("t_moskva", 0, -590+20*math.sin(t*.5), 2200, 900)
    s.add("tower", -270, -190, 1800, 500); s.add("basil", 345, -60, 1350, 500); s.add("rowhouse", -470, 210, 1000, 900, r=-1); s.add("apartment", 560, 130, 850, 560, r=1.5)
    s.add("ground", 0, 985, 480, 1900, boil=False); s.add("rest_open" if t > 1.95 else "rest", 0, 240, 500, 980)
    if t > 2.0:
        u = io(prog(t, 2.0, 4.6)); bob = abs(math.sin(t*5.2))*7*(1-u) 
        s.add("boss", 0, lerp(475, 520, u)-bob, 440-60*u, lerp(84, 132, u), r=1.6*math.sin(t*5.2)*(1-u), op=prog(t, 2.0, 2.25))
    s.add("lamp", -455, 250, 120, 135); s.add("lamp", 470, 330, -120, 165)
    if t < 5.6: s.slide(t, .22, "t_date", -40, -390, 60, 760, dx=-1200, r=-4)
    elif t < 6.1: s.add("t_date", -40-1500*inn(prog(t, 5.5, 6)), -390, 60, 760, r=-4)
    if t > 5.55:
        u = out(prog(t, 5.55, 6.5)); s.add("aim", 0+130*(1-u), 410-200*(1-u), 370, lerp(2600, 330, u), r=70*(1-u), boil=False)
        u = back(prog(t, 5.75, 6.5)); s.add("sniper", 185+1200*(1-u), 330, -150, 520, r=-2)
        s.slam(t, 7.0, "t_sniper", 130, -20, -200, 330, r=-6)
    snow(s, t, 70, 1)
    c = cam(t, x=keys(t, (0, 0), (2, 60), (5.4, -70), (7.2, 40)), y=keys(t, (0, 0), (2, 120), (5, 190), (7.2, 130)), z=keys(t, (0, 0), (2.0, 430), (5.4, 640), (7.2, 560)), roll=keys(t, (0, 0), (2, -1.6), (5.4, 1.2)), yaw=keys(t, (0, 0), (2, 1.5), (5.4, -2)),
            focus=keys(t, (0, 900), (2, 500)), dof=.55, sh=prog(t, 0, .4))
    if t > 7.5: c = dive(t, c, world(0, 374, 380), 105, inn(prog(t, 7.5, 8.2)))
    return s, c

def s2(t):
    s = S(200); s.add("bg_grey", 0, 0, 1300, 2300, boil=False); s.add("dots", 0, 150, 1100, 1700, boil=False); s.add("sun", 0, -90, 850, 900, r=t*3, boil=False)
    s.slide(t, 8.3, "t_ded", 0, -640, 650, 720, dy=-700); s.slide(t, 8.4, "t_hasan", 0, -330, 420, 850, dx=1300, d=.6)
    s.add("scrap2", -520, 420, 330, 800, r=20); s.add("n_shot", 440, 330, 280, 660, r=9); s.add("tower", -430, -40, 520, 330, r=-4); s.add("basil", 440, -60, 560, 380, r=4)
    s.add("bust", 0, 330, 0, 1000)
    s.slam(t, 8.55, "strip", -14, 62, -30, 430+650*inn(prog(t, 12.4, 12.88)), r=-3, spin=-20)
    s.slam(t, 9.1, "t_name", 0, 205, -170, 740, r=-3, op2=1-prog(t, 12.6, 12.78))
    s.slam(t, 11.35, "t_grandpa", 0, 325, -240, 740, op2=1-prog(t, 12.6, 12.78), r=-4, spin=6, big=1.5); 
    s.add("casing1", -480+20*math.sin(t), -560+(t-8)*50, -650, 230, r=t*25); s.add("casing2", 500, 700-(t-8)*70, -700, 260, r=-t*30)
    c = cam(t, x=keys(t, (8.1, 60), (12.9, -70)), y=30, z=keys(t, (8.1, 60), (12.9, 260)), roll=keys(t, (8.1, -1.5), (12.9, 1.5)), yaw=keys(t, (8.1, -2.5), (12.9, 3)), dof=.8)
    if t < 8.75: c = dive(t, c, world(0, 60, 0), 480, 1-out(prog(t, 8.15, 8.75)))
    if t > 12.4: c = dive(t, c, (-14, 62, -30), 75, inn(prog(t, 12.4, 12.9)))
    return s, c

def s3(t):
    s = S(300); s.add("bg_red", 0, 0, 1700, 2500, boil=False); s.add("dots", 0, 200, 1400, 1900, boil=False)
    s.slide(t, 12.9, "t_vor", 0, -600, 900, 830, dy=-900); s.slide(t, 13.05, "t_zak", 0, -255, 650, 1060, dx=-1300)
    for i, x in enumerate((-375, 375)): s.slide(t, 13.1+.1*i, "star", x, -40, 300, 300, dx=x*2); s[-1].r = (t*22)*(1 if i else -1) if t > 13.2 else 0
    s.slide(t, 12.9, "board", 0, 430, 120, 1650, dy=1100, d=.4, boil=False)
    for x, y, z, w in ((-250, 300, 90, 130), (250, 300, 90, 130), (-370, 350, -40, 190), (370, 350, -40, 190)): s.slide(t, 13.0+abs(x)*.0006, "pawn", x, y, z, w, dy=900)
    s.slide(t, 12.95, "king", 0, 40, 0, 330, dy=1500, d=.5)
    for x, y, z, w in ((-560, 480, -480, 400), (580, 520, -560, 460)): s.add("pawn_k", x, y, z, w)
    s.slam(t, 15.3, "crown", 0, -480, -10, 330, r=-5, big=1.4)
    s.slam(t, 13.35, "t_thief", 0, 170, -200, 780, r=-3); s.slam(t, 14.95, "t_rank", 0, 300, -240, 620, r=2)
    c = cam(t, x=keys(t, (12.9, -170), (16.9, 190)), y=keys(t, (12.9, -60), (16.9, 30)), z=keys(t, (12.9, 120), (16.9, 300)), yaw=keys(t, (12.9, 6), (16.9, -7)), roll=keys(t, (12.9, -2), (16.9, 1.5)), dof=.8)
    if t < 13.4: c.z += 900*(1-out(prog(t, 12.85, 13.4)))
    return s, c

def apt_window():
    a = T["apt_hole"]; k = 940/a.w; x = 210+((APT_WIN[0]+APT_WIN[2])/2-a.w/2)*k; y = -90+((APT_WIN[1]+APT_WIN[3])/2-a.h/2)*k; return x, y, (APT_WIN[2]-APT_WIN[0])*k, (APT_WIN[3]-APT_WIN[1])*k
def s4(t):
    s = S(400); portal = t > 21.36; wx, wy, ww, wh = apt_window(); gone = 1-prog(t, 20.95, 21.2)
    if not portal:
        s.add("bg_ink", 0, 0, 1800, 2700, boil=False); s.add("dots_r", -300, -200, 1500, 1500, boil=False); s.add("tower", -390, -130, 1000, 520, r=-2)
        s.add("ground", 0, 800, 330, 1900, boil=False)
    s.add("glow", wx, wy, 306, ww*3.4, op=1-prog(t, 21.2, 21.5), boil=False)
    s.add("apt_hole", 210, -90, 300, 940, boil=False); s.add("glow", wx, wy, 295, ww*5, op=.5*(1-prog(t, 20.9, 21.3)), add=True, boil=False)
    s.slide(t, 16.75, "t_2010", -80, -560, 60, 660, dx=-900, op=gone); s.slide(t, 17.1, "t_tver", -40, -345, -60, 680, dx=1200, r=-3, op=gone)
    s.add("car", -270, 330, 20, 820); s.add("guard", 85, 225, -10, 215); s.add("boss", 285, 235, -60, 235, tint=None)
    if t > 17.95:
        a, b = np.array([wx, wy]), np.array([285., 130.]); u = out(prog(t, 17.95, 18.1)); m = a+(b-a)*u/2; L = np.hypot(*(b-a))*u
        s.add("line", m[0], m[1], -70, L, r=math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])), op=1-prog(t, 19.0, 19.5), boil=False)
    for i, (x, y, w) in enumerate(((180, 40, 210), (385, 175, 240), (130, -80, 170))): s.slam(t, 17.95+i*.18, "hole", x, y, -75, w, big=1.4, d=.08)
    if t > 18.85: u = back(prog(t, 18.85, 19.4)); s.add("n_2010", -120-1200*(1-u), 40, -200, 540, r=-7-20*(1-u), op=gone)
    s.slam(t, 20.42, "t_survived", 0, 215, -260, 760, r=-8, big=3, d=.14, op2=gone)
    snow(s, t, 45, 4, -900, 200)
    c = cam(t, x=keys(t, (16.6, -120), (21, 90)), y=keys(t, (16.6, 40), (21, -20)), z=keys(t, (16.6, 0), (21, 230)), yaw=keys(t, (16.6, 4), (21, -3)), roll=keys(t, (16.6, 1.5), (21, -1)), dof=.7)
    if t > 20.95: c = dive(t, c, world(wx, wy, 300), 95, inn(prog(t, 20.95, 21.7))**.8)
    return s, c

STAIR = 1600                            # on-screen width of the stairwell wall
def room(s, t, op=1.): s.add("stairwell", 0, -40, 400, STAIR, boil=False)
def s5(t):
    s = S(500); room(s, t); s.add("glow", 0, -40, 380, 1500, op=.16, add=True, boil=False)
    s.slide(t, 22.1, "t_2013", 0, -610, 220, 640, dy=-700)
    u = inn(prog(t, 24.0, 24.45)); s.add("sniper", 110+1300*u, 130, 0, 800, r=6*u)
    if t > 24.15: s.slide(t, 24.15, "t_stair", -170, -420, -120, 560, dx=-1100, r=-4)
    s.slam(t, 25.0, "chair", -190, 110, -60, 500, r=-4); s.slide(t, 25.08, "t_chair", 230, -150, -150, 600, dx=1100, r=3, op=1-prog(t, 26.0, 26.2))
    if t > 26.05: s.add("shade", 0, 60, -100, 1900, op=.55*prog(t, 26.05, 26.2), boil=False)
    s.slam(t, 26.05, "rifle", 0, 40, -220, 1040, r=-12, spin=-20); s.slide(t, 26.2, "t_rifle", 40, 330, -280, 680, dy=700, r=-3)
    q = np.random.RandomState(8)
    for i in range(26): s.add("flake", q.uniform(-600, 600)+30*math.sin(t*.4+i), (q.uniform(0, 1900)-t*14) % 1900-950, q.uniform(-800, 300), q.uniform(3, 8), op=.5, boil=False)
    c = cam(t, x=keys(t, (21.6, 60), (24, 0), (27.2, -40)), y=keys(t, (21.6, -10), (27, 30)), z=keys(t, (21.5, -30), (24, 150), (27.2, 230)), yaw=keys(t, (21.6, -4), (24, 1), (27.2, 4)), roll=keys(t, (21.6, -1), (27.2, 1.5)), dof=.7)
    if t > 26.95: c = dive(t, c, world(-28, -95, -220), 90, inn(prog(t, 26.95, 27.5)))
    return s, c

def s6(t):
    """through the scope; returns also scope radius"""
    s = S(600); s.add("bg_cream", 0, 0, 1800, 2700, boil=False); s.add("sun", -260, -420, 1500, 700, boil=False); s.add("tower", 300, -300, 1200, 480); s.add("rowhouse", -560, 60, 800, 900); s.add("apartment", 640, 40, 700, 600)
    op = t > 28.95; s.add("ground", 0, 830, 280, 1900, boil=False); s.add("rest_open" if op else "rest", 0, 0, 300, 1150)
    if op: 
        s.add("glow", 0, 250, 290, 700, op=.55, add=True, boil=False); hit = t >= SHOTS[0]; u = io(prog(t, 29.0, 30.05))
        s.add("guard", lerp(20, 105, u), lerp(258, 275, u), 230, lerp(90, 125, u), op=prog(t, 29.25, 29.4), r=1.5*math.sin(t*9)*(not hit))
        s.add("boss", -20*u, lerp(262, 285, u), 180, lerp(100, 150, u), op=prog(t, 28.97, 29.1), r=1.5*math.sin(t*8)*(not hit)+(-3 if hit else 0), tint=RED if hit else None)
        if hit: v = t-SHOTS[0]; s.add("cap", -20+150*v, 130-330*v+430*v*v, 120, 62, r=v*260)
    for i, h in enumerate(SHOTS):
        if t >= h: x, y = ((-150, 150), (165, 60), (-90, -40), (215, 210), (60, -95), (-215, 30))[i]; s.slam(t, h, "hole", x, y, 170, 120, big=1.5, d=.06, r=i*50)
    snow(s, t, 45, 6, -200, 1000)
    c = cam(t, x=18*math.sin(t*1.7), y=keys(t, (27.3, 60), (28.8, 190), (30, 235))+12*math.sin(t*2.3), z=keys(t, (27.2, 0), (28.8, 520), (30.0, 860)), roll=1.2*math.sin(t*.9), focus=300, dof=.8)
    ov = S(650); r = keys(t, (27.0, 60), (27.55, 1250), (28.6, 720), (30, 600))
    ov.add("reticle", 0, 0, 0, 1500, boil=False)
    fg = S(680)
    if t < 29.4:
        e = inn(prog(t, 28.95, 29.35)); fg.slide(t, 27.5, "clock", -270-900*e, -560, -100, 430, dx=-900, r=-6+30*e); fg.slide(t, 27.62, "t_230", 160+1100*e, -470, -200, 640, dx=1100, r=-4)
    k = sum(t >= h for h in SHOTS)
    if k: fg.add(f"tally{k}", 0-(560-T[f'tally{k}'].w)*.0, -600, -100, 460*T[f"tally{k}"].w/T["tally6"].w)
    if k: fg[-1].x = (-230+230*T[f"tally{k}"].w/T["tally6"].w)*(1400/1500)
    return s, c, ov, fg, r

CASE = [(-330, -190, "casing1", 240), (300, -270, "casing2", 230), (-420, 190, "casing2", 230), (395, 60, "casing0", 170), (60, -300, "casing1", 220), (400, 215, "casing2", 230)]
def casings(s, t, dyn=True):
    for i, (x, y, n, w) in enumerate(CASE):
        t0 = 31.2+.09*i; u = prog(t, t0, t0+.62)
        if u <= 0: s.n += 1; continue
        e = u*u*(3-2*u); s.add(n, x*lerp(.3, 1, e), lerp(-1500, y, e), lerp(-620, -90, e), w, r=(1-u)*700*(1 if i % 2 else -1)+i*37)
def s7(t):
    s = S(700); s.add("bg_snow", 0, 0, 800, 2100, boil=False); s.add("dots", -350, 500, 700, 1100, op=.5, boil=False); s.add("scrap1", 60, 60, 420, 1250, r=-8);
    s.add("n_shot", 250, -480, 330, 720, r=8); s.slam(t, 31.85, "t_six", -300, -470, 60, 330, r=-6)
    s.add("cap", 210, -90, 0, 470, r=8); s.add("king_down", -30, 150, -20, 880, r=-9)
    s.slide(t, 33.1, "carnation", -330, 60, -130, 400, dx=-700, dy=500, r=28); s.slam(t, 33.55, "t_years", 20, 335, -170, 720, r=-2, big=1.4)
    snow(s, t, 40, 7, -900, 0)
    c = cam(t, x=keys(t, (31.3, 0), (35.3, 40)), y=keys(t, (31.3, -40), (35.3, 30)), z=keys(t, (31.3, -60), (35.3, 260)), roll=keys(t, (31.3, -9), (35.3, 5)), dof=.7); return s, c

def mp(k): m = T["mapinfo"]; x, y = m[k]; return (x-m["W"]/2)*.8, (y-m["H"]/2)*.8
def s8(t):
    s = S(800); s.add("bg_cream", 0, 0, 700, 3600, boil=False); s.add("map", 0, 0, 200, 1600, boil=False); A, B = mp("moscow"), mp("istanbul")
    s.add("t_msk", A[0]-20, A[1]-190, 40, 330, r=-4); s.add("tower", A[0]-430, A[1]-40, 60, 330, r=-6)
    s.add("pin", A[0], A[1]-50, 120, 90)
    s.slide(t, 35.3, "idcard", 60, -160, -20, 520, dx=900, r=5, d=.55)
    if t > 35.3: l = s[-1]; k = 520/T["idcard"].w; a = math.radians(l.r); s.add("rival", 0, 0, -24, 455, r=l.r); m = s[-1]; m.x, m.y = l.x+math.sin(a)*-20*k, l.y-28*k+6; m.id = l.id
    s.slam(t, 36.3, "t_rival", 85, 122, -120, 500, r=-4)
    if t > 37.7:
        u = io(prog(t, 37.7, 39.3)); a, b = np.array(A), np.array(B); m = a+(b-a)*u/2; s.add("line", m[0], m[1], 110, np.hypot(*(b-a))*u, r=math.degrees(math.atan2(*(b-a)[::-1])), boil=False)
    s.slam(t, 37.4, "t_2016", -190, 235, 60, 480, r=-8)
    s.slam(t, 38.95, "xx", 60, -170, -140, 560, big=1.8, d=.12)
    s.slide(t, 39.35, "mosque", B[0]+70, B[1]-150, 0, 620, dy=700); s.slide(t, 39.4, "pin", B[0]+20, B[1]+60, -60, 110, dy=-900); s.slam(t, 40.0, "t_ist", B[0]+60, B[1]+90, -160, 560, r=-4)
    for i, (x, y) in enumerate(((-520, -500), (560, 250), (-560, 640))): s.add(f"casing{i}", x, y, -600, 240, r=i*70+t*6)
    c = cam(t, x=keys(t, (35, A[0]*.7), (36.2, 40), (37.3, -40), (38.7, 20), (39.8, B[0]*.95)), y=keys(t, (35, A[1]*.9), (36.2, -120), (38.7, -60), (39.8, B[1]-190), (41, B[1]-220)), z=keys(t, (35, 420), (36.2, 60), (37.4, 160), (38.8, 330), (39.4, 120), (41, 330)),
            roll=keys(t, (35, 5), (37, -2), (39, 3), (40, -2)), pitch=keys(t, (35, 0), (36.5, 9), (39, 4), (41, 8)), dof=.7)
    return s, c

def s9a(t):
    s = S(900); s.add("bg_wood", 0, 0, 900, 2400, boil=False); s.add("map", 300, 500, 700, 1100, r=17); s.add("n_susp", -330, -440, 420, 760, r=-10); s.add("n_shot", 420, -480, 380, 640, r=12)
    s.add("folder", 20, 10, 200, 880, r=2, boil=False); s.slide(t, 41.35, "idcard", 0, -40, 40, 560, dy=-1300, r=-3)
    s.slam(t, 41.6, "t_q", 0, -70, 0, 250, r=4, big=1.7, op2=1-.8*prog(t, 44.95, 45.05))
    s.slide(t, 40.95, "rifle", -140, 400, -60, 900, dx=-1500, r=9); s.slide(t, 41.05, "casing2", 400, 230, -80, 190, dx=900, r=20); s.slide(t, 41.1, "casing0", -430, 120, -90, 130, dx=-900, r=60)
    s.slam(t, 42.95, "t_unknown", 0, 190, -120, 620, r=-6, big=2.6, d=.13); s.slam(t, 45.0, "t_suspended", 0, -110, -180, 830, r=-11, big=3, d=.13)
    s.add("shade", -620, -800, -700, 900, op=.8, boil=False)
    c = cam(t, x=keys(t, (40.8, -60), (46, 60)), y=keys(t, (40.8, 40), (46, -20)), z=keys(t, (40.8, 60), (46, 290)), roll=keys(t, (40.8, 4), (46, -3)), yaw=keys(t, (40.8, 3), (46, -4)), dof=.7)
    if t < 41.45: c.z += 700*(1-out(prog(t, 40.85, 41.45)))
    return s, c

def s9b(t):
    """empty chair; the street outside is scene 1 itself, so flying through the pane loops the short"""
    s = S(950); u = prog(t, 46.9, 49.5)
    s.add("walker", lerp(-60, -90, u), lerp(110, 95, u)-abs(math.sin(t*5))*6, lerp(560, 1500, u), lerp(250, 75, u), r=1.5*math.sin(t*5), op=(1-prog(t, 49.0, 49.5))*prog(t, 45.0, 45.1))
    room(s, t); s.add("chair", 190, 270, 60, 470, r=2, op=1); s.add("casing1", -250, 455, 0, 120, r=15); s.add("glow", 0, -40, 380, 1500, op=.13, add=True, boil=False)
    c = cam(t, x=keys(t, (45.6, 120), (49, 0)), y=keys(t, (45.6, 20), (49, 0)), z=keys(t, (45.6, -20), (49, 60)), yaw=keys(t, (45.6, -5), (49, 0)), roll=keys(t, (45.6, 2), (49, 0)), dof=.5, sh=1-prog(t, 48.8, 49.4))
    if t > 48.95: k = STAIR/1500; c = dive(t, c, world((541-750)*k, (1202-1050)*k-40, 400), 330, io(prog(t, 48.95, END-.03)))
    return s, c
