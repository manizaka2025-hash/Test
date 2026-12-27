#!/bin/bash
# cards.html -> tex/*.png -> tex.js, then bundle the 3D code
set -e; cd "$(dirname "$0")"; [ -n "$1" ] || node textures.cjs
python3 -c "
import base64,glob,os,json;print('window.TEX='+json.dumps({os.path.basename(f)[:-4]:'data:image/png;base64,'+base64.b64encode(open(f,'rb').read()).decode() for f in sorted(glob.glob('tex/*.png'))}))">tex.js
npx esbuild src/main.js --bundle --minify --outfile=bundle.js --log-level=warning
