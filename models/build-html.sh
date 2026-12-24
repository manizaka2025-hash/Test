#!/bin/sh
# Pack each model into html/<name>.html: one offline file with code, styles, font, images and data inside.
set -e
cd "$(dirname "$0")" && ./build.sh >/dev/null && mkdir -p html
for m in earth dna generator; do
  npx --yes esbuild@0.25.10 dist/$m/app.js --bundle --format=esm --minify --alias:three=./dist/$m/lib/three.module.js --log-level=warning --outfile=dist/$m.bundle.js
done
python3 - <<'P'
import base64,re,urllib.request
b64=lambda b:base64.b64encode(b).decode()
req=urllib.request.Request('https://fonts.googleapis.com/css2?family=Jost:wght@400;500&display=swap',headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'})
css=urllib.request.urlopen(req).read().decode()
blocks=[b for s,b in re.findall(r'/\* ([\w-]+) \*/\s*(@font-face \{.*?\})',css,re.S) if s in('latin','latin-ext')]
cache={}
def face(m):
    u=m.group(1)
    if u not in cache: cache[u]=b64(urllib.request.urlopen(u).read())
    return 'url(data:font/woff2;base64,'+cache[u]+')'
font=re.sub(r'url\((https:[^)]+)\)',face,'\n'.join(blocks));assert cache
names={'earth':'Inside the Earth','dna':'DNA at work','generator':'Generator and motor'}
for m,n in names.items():
    d=f'dist/{m}/';h=open(d+'index.html').read();js=open(f'dist/{m}.bundle.js').read()
    if m=='earth':
        for f,t in(('tex/earth.jpg','image/jpeg'),('tex/topo.jpg','image/jpeg'),('plates.json','application/json')):
            assert js.count('./'+f)==1;js=js.replace('./'+f,f'data:{t};base64,'+b64(open(d+f,'rb').read()))
    h=re.sub(r'<link rel="stylesheet" href="https://fonts[^>]*>\n',lambda _:'<style>'+font+'</style>\n',h)
    h=h.replace('<link rel="stylesheet" href="./shell.css">','<style>'+open(d+'shell.css').read()+'</style>')
    h=re.sub(r'<script type="importmap">.*?</script>\n','',h)
    h=h.replace('<script type="module" src="./app.js"></script>','<script type="module">/* Includes three.js, MIT License, Copyright 2010-2025 three.js authors */\n'+js+'</script>')
    assert './' not in re.sub(r'<script type="module">.*','',h,flags=re.S)
    open(f'html/{n}.html','w').write(h);print(n,round(len(h)/1e6,2),'MB')
P
