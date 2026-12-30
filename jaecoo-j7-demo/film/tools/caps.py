from PIL import Image,ImageDraw,ImageFont,ImageFilter
F='/usr/share/fonts/opentype/inter/InterDisplay-%s.otf';D='/tmp/claude-0/s/336577718465/scratchpad/'
C=[(.9,5.4,'Jaecoo J7','Plug-in hybrid SUV',118),(8.2,12.6,'Full-height grille','Stacked LED headlights',84),(14.6,19.4,'19-inch alloys','Red brake calipers',84),
(25.6,30.4,'412-litre boot','Seats up, with a lift-up tailgate',84),(32.6,37.0,'Panoramic roof','The front panel slides open',84),(41.0,45.2,'14.8-inch touchscreen','With a digital driver display',84),
(48.9,52.0,'Room for five','Tan and black two-tone seats',84),(59.8,64.2,'204 PS combined','Petrol engine and electric motor',84),(67.6,71.2,'18.3 kWh battery','Up to 56 miles on electric power',84),(71.8,75.8,'40 kW rapid charging','30 to 80% in about 20 minutes',84),(80.0,84.6,'Jaecoo J7','Up to 745 miles combined range',118)]
def build():
    r=[]
    for i,(a,b,t,s,z) in enumerate(C):
        im=Image.new('RGBA',(1080,420));f1,f2=ImageFont.truetype(F%'SemiBold',z),ImageFont.truetype(F%'Medium',44)
        sh=Image.new('L',im.size,0);d=ImageDraw.Draw(sh);y=60+118-z
        for D2,fl in((d,1),):
            D2.text((80,y),t,font=f1,fill=255);D2.text((84,y+z*1.28),s,font=f2,fill=255)
        assert d.textlength(t,f1)<860 and d.textlength(s,f2)<860,t
        g=sh.filter(ImageFilter.GaussianBlur(22)).point(lambda v:min(190,int(v*1.5)));g2=sh.filter(ImageFilter.GaussianBlur(4)).point(lambda v:int(v*.55))
        k=Image.new('RGBA',im.size,(12,8,6,0));k.putalpha(g);k2=Image.new('RGBA',im.size,(12,8,6,0));k2.putalpha(g2);im=Image.alpha_composite(k,k2)
        d=ImageDraw.Draw(im);d.text((80,y),t,font=f1,fill=(255,255,255,255));d.text((84,y+z*1.28),s,font=f2,fill=(255,240,226,255))
        im.save(D+f'cap{i}.png');r.append((a,b))
    return r
T=build();inp=[];fl=[];last='0:v'
for i,(a,b) in enumerate(T):
    inp+=['-loop','1','-framerate','60','-t',f'{b-a:.2f}','-i',f'cap{i}.png'];L=b-a
    fl.append(f"[{i+1}:v]format=rgba,fade=in:st=0:d=0.6:alpha=1,fade=out:st={L-.5:.2f}:d=0.5:alpha=1,setpts=PTS+{a}/TB[c{i}]")
    fl.append(f"[{last}][c{i}]overlay=0:'1290+26*pow(1-min((t-{a})/0.8,1),3)':eof_action=pass[v{i}]");last=f'v{i}'
open(D+'caps.filter','w').write(';\n'.join(fl)+f';\n[{last}]format=yuv420p[out]');open(D+'caps.args','w').write('\n'.join(inp))
