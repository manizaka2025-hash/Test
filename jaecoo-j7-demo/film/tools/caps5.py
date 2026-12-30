from PIL import Image,ImageDraw,ImageFont,ImageFilter
import os
F='/usr/share/fonts/opentype/inter/InterDisplay-%s.otf';D='/tmp/claude-0/s/336577718465/scratchpad/five/'
C={1:[(.8,4.6,'Jaecoo J7','Plug-in hybrid SUV',118),(6,10,'Up to 56 miles electric','Then a 1.5 turbo petrol engine',84),(11.4,15,'204 PS, 310 Nm','0 to 62 mph in 8.5 seconds',84),(17.6,22.4,'Up to 745 miles','Combined electric and petrol range',84),(26.4,30.2,'500-litre boot','1,265 litres with the seats folded',84),(35.4,38.6,'14.8-inch touchscreen','With a digital driver display',84),(40.4,43.6,'Jaecoo J7','Made for the long way round',118)],
2:[(.8,4.4,'Jaecoo J7','Plug-in hybrid SUV',118),(6.4,9.6,'19-inch alloys','Red brake calipers',84),(10.6,13.8,'LED headlights','Full-height grille',84),(17.6,20.6,'Room for five','14.8-inch central touchscreen',84),(25.4,29.6,'204 PS combined','Petrol engine and electric motor',84),(32.6,36.8,'18.3 kWh battery','Up to 56 miles electric',84),(40.4,43.6,'Jaecoo J7','Electric for the city',118)],
3:[(.8,4.4,'Jaecoo J7','Plug-in hybrid SUV',118),(5.6,9.8,'Panoramic roof','The front section slides open',84),(12.6,17,'4.5 metres long','1.87 metres wide',84),(20.4,25.6,'Heated front seats','Ventilated for summer, too',84),(31.6,37,'7-year warranty','Or 100,000 miles',84),(40.2,43.6,'Jaecoo J7','Ready for winter',118)],
4:[(.8,4.6,'Jaecoo J7','Plug-in hybrid SUV',118),(6.6,10.6,'200 mm ground clearance','600 mm wading depth',78),(12.6,17,'21° approach angle','29° departure angle',84),(20,24.4,'2,672 mm wheelbase','19-inch wheels',84),(27.4,31.4,'500-litre boot','1,265 litres with the seats folded',84),(37.4,40,'Panoramic roof','The front section slides open',84),(41.2,44.6,'Jaecoo J7','Off the beaten track',118)],
5:[(.8,5.2,'Jaecoo J7','Plug-in hybrid SUV',118),(8,12.4,'LED headlights','Full-height grille',84),(14.4,19.4,'204 PS combined','0 to 62 mph in 8.5 seconds',84),(24.6,29,'18.3 kWh battery','LFP cells, up to 56 miles electric',84),(29.8,34.6,'40 kW rapid charging','30 to 80% in about 20 minutes',84),(40.4,44.6,'Jaecoo J7','Up to 745 miles combined range',118)]}
for v,cs in C.items():
    inp=[];fl=[];last='bg'
    for i,(a,b,t,s,z) in enumerate(cs):
        im=Image.new('RGBA',(1080,420));f1,f2=ImageFont.truetype(F%'SemiBold',z),ImageFont.truetype(F%'Medium',44);sh=Image.new('L',im.size,0);d=ImageDraw.Draw(sh);y=60+118-z
        d.text((80,y),t,font=f1,fill=255);d.text((84,y+z*1.28),s,font=f2,fill=255);assert d.textlength(t,f1)<960 and d.textlength(s,f2)<900,t
        k=1.25 if v in(3,4) else 1
        for bl,mx,am in((26,210,1.7*k),(5,190,.6*k)):
            q=Image.new('RGBA',im.size,(14,12,14,0));q.putalpha(sh.filter(ImageFilter.GaussianBlur(bl)).point(lambda p:min(mx,int(p*am))));im=Image.alpha_composite(im,q)
        d=ImageDraw.Draw(im);d.text((80,y),t,font=f1,fill=(255,255,255,255));d.text((84,y+z*1.28),s,font=f2,fill=(255,246,238,255));im.save(D+f'c{v}_{i}.png')
        L=b-a;inp+=['-loop','1','-framerate','60','-t',f'{L:.2f}','-i',D+f'c{v}_{i}.png']
        fl+=[f"[{i+1}:v]format=rgba,fade=in:st=0:d=0.6:alpha=1,fade=out:st={L-.5:.2f}:d=0.5:alpha=1,setpts=PTS+{a}/TB[c{i}]",f"[{last}][c{i}]overlay=0:'1290+26*pow(1-min((t-{a})/0.8,1),3)':eof_action=pass[v{i}]"];last=f'v{i}'
    open(D+f'f{v}.txt','w').write("[0:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,noise=alls=2:allf=t[bg];\n"+';\n'.join(fl)+f";\n[{last}]format=yuv420p[out]");open(D+f'a{v}.txt','w').write('\n'.join(inp+['-i',D+f'master{v}.wav']));open(D+f'n{v}.txt','w').write(str(len(cs)+1))
