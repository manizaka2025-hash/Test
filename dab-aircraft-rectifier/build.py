"""Builds the DAB schematic: schematic.svg (named layers, plain attributes) and index.html (animated)."""
import pathlib
LIT=dict(ink="#15181d",mute="#5b626d",ac="#a85d00",hv="#d3201a",lv="#0a4fd6",on="#ffd84a",bg="#ffffff",box="#eef1f5")
def build(C, live):
    T,B=150,510
    o=[]
    def g(id,*parts,**kw):
        a=''.join(f' {k.replace("_","-")}="{v}"' for k,v in kw.items())
        o.append(f'<g id="{id}"{a}>'+''.join(parts)+'</g>')
    def p(d,c="ink",w=2.5,x=''): return f'<path d="{d}" fill="none" stroke="{C[c]}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {x}/>'
    def dot(x,y,c="ink"): return f'<circle cx="{x}" cy="{y}" r="5" fill="{C[c]}"/>'
    def t(x,y,s,c="ink",a="start",z=20,w=500): return f'<text x="{x}" y="{y}" fill="{C[c]}" font-size="{z}" font-weight="{w}" text-anchor="{a}">{s}</text>'
    def coilh(x,y,c): return p(f'M{x} {y}'+' a7.5 7.5 0 0 1 15 0'*4,c)
    def diode(x,y,c): return f'<path d="M{x-13} {y+11}H{x+13}L{x} {y-11}Z" fill="{C[c]}"/>'+p(f'M{x-13} {y-11}H{x+13}',c,3)
    def cap(x,y,c): return p(f'M{x} {T}V{y-7}M{x-20} {y-7}H{x+20}M{x-20} {y+7}H{x+20}M{x} {y+7}V{B}',c)
    def fet(x,y,c,name):
        d=(f'M{x} {y-40}V{y-16}H{x-14}M{x-14} {y+16}H{x}V{y+40}M{x-14} {y-22}V{y-10}M{x-14} {y-6}V{y+6}M{x-14} {y+10}V{y+22}'
           f'M{x-14} {y}H{x}V{y+16}M{x-21} {y-18}V{y+18}H{x-36}M{x} {y-30}H{x+20}V{y+30}H{x}')
        return (f'<g id="{name}">'+p(d,c)+f'<path d="M{x-12} {y}l9 -5v10Z" fill="{C[c]}"/>'
          +f'<path d="M{x+12} {y+7}H{x+28}L{x+20} {y-7}Z" fill="{C[c]}"/>'+p(f'M{x+12} {y-7}H{x+28}',c)
          +t(x+40,y+7,name,"ink","start",20,700)+'</g>')
    # section titles
    g("titles",t(180,62,"Generator and rectifier","ink","middle",23,700),t(180,90,"3-phase 115 V AC, 400 Hz","ac","middle"),
      t(625,62,"Primary H-bridge","ink","middle",23,700),t(625,90,"270 V DC side","hv","middle"),
      t(872,62,"Transformer","ink","middle",23,700),t(872,90,"10 : 1, isolated","mute","middle"),
      t(1095,62,"Secondary H-bridge","ink","middle",23,700),t(1095,90,"28 V DC side","lv","middle"),
      t(1420,62,"Aircraft 28 V bus","ink","middle",23,700),t(1420,90,"100 A, 2.8 kW","lv","middle"))
    ph=[("A",250,215),("B",330,275),("C",410,335)]
    g("switch-on",*[f'<rect id="{n}{i+1}-on" x="{x-42}" y="{y-36}" width="76" height="72" rx="8" fill="{C["on"]}" opacity="{1 if i in (0,3) else 0}"/>'
      for n,xs in (("S",(560,690)),("Q",(1010,1140))) for i,(x,y) in enumerate([(xs[0],225),(xs[0],435),(xs[1],225),(xs[1],435)])])
    # current-flow layers (drawn in the direction of positive current)
    def ch(x,y,down): 
        q=[f'V{y-16}H{x-14}V{y+16}H{x}V{y+40}',f'V{y+16}H{x-14}V{y-16}H{x}V{y-40}']
        return q[0] if down else q[1]
    F={
     "flow-pri-S1S4":("hv",f'M475 330V{T}H560{ch(560,225,1)}V290H850V370H690{ch(690,435,1)}V{B}H475Z'),
     "flow-pri-S2S3":("hv",f'M475 330V{B}H560{ch(560,435,0)}V290H850V370H690{ch(690,225,0)}V{T}H475Z'),
     "flow-sec-Q1Q4":("lv",f'M1235 330V{B}H1140{ch(1140,435,0)}V370H894V290H1010{ch(1010,225,0)}V{T}H1235Z'),
     "flow-sec-Q2Q3":("lv",f'M1235 330V{T}H1140{ch(1140,225,1)}V370H894V290H1010{ch(1010,435,1)}V{B}H1235Z'),
     "flow-battery":("lv",f'M1235 330V{T}H1500V{B}H1235Z'),"flow-load":("lv",f'M1385 {T}V{B}')}
    for n,y,x in ph:
        for m,y2,x2 in ph:
            if n!=m: F[f"flow-ac-{n}{m}"]=("ac",f'M30 {y}H{x}V{T}H475V{B}H{x2}V{y2}H30Z')
    vis={"flow-pri-S1S4","flow-sec-Q1Q4","flow-battery","flow-load","flow-ac-AB"}
    for k,(c,d) in F.items():
        g(k,p(d,c,11,'stroke-dasharray="0.1 23.9" class="dash"'),**({"class":"flow"}|({} if k in vis else {"display":"none"})))
    # AC source
    s=[p("M30 250V410","ac"),dot(30,330,"ac"),t(22,440,"N","ac","middle")]
    for n,y,x in ph:
        s+=[p(f'M30 {y}H46M90 {y}H110M170 {y}H{x}',"ac"),f'<circle cx="68" cy="{y}" r="22" fill="none" stroke="{C["ac"]}" stroke-width="2.5"/>',
            p(f'M56 {y}q6 -14 12 0t12 0',"ac"),coilh(110,y,"ac"),t(140,y-16,f'L{n.lower()}',"mute","middle",18),dot(x,y,"ac")]
    s+=[t(68,212,"AC gen","ac","middle",18)]
    g("ac-source",*s)
    r=[]
    for i,(n,y,x) in enumerate(ph):
        r+=[p(f'M{x} {T}V{B}',"ac"),diode(x,198,"ac"),diode(x,462,"ac"),t(x+17,190,["D1","D3","D5"][i],"ink","start",17),t(x+17,490,["D4","D6","D2"][i],"ink","start",17)]
    g("rectifier",*r)
    # HV rails
    g("dc-link-270V",p(f'M215 {T}H370M430 {T}H690M215 {B}H690',"hv",3),coilh(370,T,"hv"),t(400,T-16,"Ldc","mute","middle",18),
      cap(475,330,"hv"),t(446,322,"C1","ink","end",20,700),t(446,348,"470 µF","mute","end",17),
      dot(475,T,"hv"),dot(475,B,"hv"),t(500,T-16,"+270 V","hv","middle",20,700),t(485,B+28,"0 V (HV return)","hv","end",17))
    def bridge(id,xa,xb,n,c):
        g(id,p(f'M{xa} {T}V185M{xa} 265V395M{xa} 475V{B}M{xb} {T}V185M{xb} 265V395M{xb} 475V{B}',c,3),
          fet(xa,225,c,n+"1"),fet(xa,435,c,n+"2"),fet(xb,225,c,n+"3"),fet(xb,435,c,n+"4"),dot(xa,290,c),dot(xb,370,c),
          dot(xa,T,c),dot(xa,B,c),dot(xb,T,c),dot(xb,B,c))
    g("primary-wiring",p("M560 290H745M805 290H850M850 370H690","hv",3),coilh(745,290,"hv"),t(775,262,"L  18.75 µH","ink","middle",18,700))
    bridge("primary-bridge",560,690,"S","hv")
    def coilv(x,side,c): return p(f'M{x} 290'+f' a10 10 0 0 {1 if side>0 else 0} 0 20'*4,c,3)
    g("isolation-barrier",p("M872 112V276M872 384V572","mute",2,'stroke-dasharray="3 9"'),t(872,562+34,"isolation barrier","mute","middle",17))
    g("transformer",coilv(850,1,"hv"),coilv(894,-1,"lv"),p("M868 286V374M876 286V374","ink",3),
      dot(838,302),dot(906,302),t(832,402,"Np 10","mute","middle",17),t(912,402,"Ns 1","mute","middle",17))
    g("secondary-wiring",p("M894 290H1010M894 370H1140","lv",3))
    bridge("secondary-bridge",1010,1140,"Q","lv")
    g("output-28V",p(f'M1010 {T}H1310M1350 {T}H1500M1010 {B}H1500',"lv",3),p(f'M1310 {T}H1350',"lv",3),
      f'<rect x="1308" y="{T-15}" width="44" height="30" rx="4" fill="{C["bg"]}" stroke="{C["lv"]}" stroke-width="2.5"/>',t(1330,T+6,"K1","ink","middle",17,700),
      cap(1235,330,"lv"),t(1210,322,"C2","ink","end",20,700),t(1210,348,"1 mF","mute","end",17),dot(1235,T,"lv"),dot(1235,B,"lv"),dot(1385,T,"lv"),dot(1385,B,"lv"),
      p(f'M1385 {T}V280M1385 380V{B}',"lv"),f'<rect x="1369" y="280" width="32" height="100" fill="none" stroke="{C["lv"]}" stroke-width="2.5"/>',
      t(1360,336,"Loads","ink","end",18,700),
      p(f'M1500 {T}V308M1500 352V{B}M1478 308H1522M1488 322H1512M1478 338H1522M1488 352H1512',"lv"),t(1470,336,"Battery","ink","end",18,700),
      t(1255,T-16,"+28 V","lv","middle",20,700),
      p(f'M1440 {B}V532M1422 532H1458M1428 539H1452M1434 546H1446',"lv"),dot(1440,B,"lv"),t(1466,545,"airframe","mute","start",17))
    # controller
    g("controller",f'<rect x="590" y="625" width="520" height="86" rx="8" fill="{C["box"]}" stroke="{C["ink"]}" stroke-width="2"/>',
      t(850,660,"Phase-shift controller","ink","middle",22,700),t(850,690,"100 kHz, 50% duty, phase φ set by 28 V loop","mute","middle",18),
      p("M625 625V532M1075 625V532","ink",2),f'<path d="M617 536h16l-8 -14Z M1067 536h16l-8 -14Z" fill="{C["ink"]}"/>',
      t(637,582,"gates S1–S4","ink","start",17),t(1063,582,"gates Q1–Q4","ink","end",17),
      p(f'M500 {T}V668H578',"mute",2,'stroke-dasharray="7 6"'),p(f'M1278 {T}V668H1122',"mute",2,'stroke-dasharray="7 6"'),
      f'<path d="M576 660v16l14 -8Z M1124 660v16l-14 -8Z" fill="{C["mute"]}"/>',dot(500,T,"mute"),dot(1278,T,"mute"),
      t(488,690,"senses 270 V","mute","end",17),t(1290,690,"senses 28 V (isolated)","mute","start",17))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 20 1560 705" font-family="Figtree, Arial, sans-serif" role="img" aria-label="Schematic: three-phase generator, six-diode rectifier, 270 volt link, primary H-bridge, series inductor and 10 to 1 transformer, secondary H-bridge, 28 volt bus with loads and battery, and a phase-shift controller">'
      +("" if live else f'<rect id="background" y="20" width="1560" height="705" fill="{C["bg"]}"/>')+'\n'.join(o)+'</svg>')
here=pathlib.Path(__file__).parent
(here/"schematic.svg").write_text(build(LIT,False))
(here/"index.html").write_text((here/"template.html").read_text().replace("<!--SCHEMATIC-->",build({k:f"var(--{k})" for k in LIT},True)))
