import json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
D='/tmp/claude-0/s/336577718465/scratchpad/ph/'
def cu(u,o):
    os.makedirs(os.path.dirname(o),exist_ok=True);r=subprocess.run(['curl','-sS','-f','-m','180','--retry','2','-o',o,u],capture_output=True,text=True)
    if r.returncode:print('FAIL',u,r.stderr[:150])
def api(a):return json.loads(subprocess.run(['curl','-sS','-m','40','https://api.polyhaven.com/files/'+a],capture_output=True,text=True).stdout)
J=[]
for a in ['wild_rooibos_bush','shrub_03','shrub_04','dry_branches_medium_01']:
    g=api(a)['gltf']['1k']['gltf'];J.append((g['url'],D+a+'/'+a+'.gltf'))
    for p,i in g['include'].items():J.append((i['url'],D+a+'/'+p))
for a in ['wasteland_clouds_puresky','table_mountain_2_puresky','evening_road_01_puresky','qwantani_late_afternoon_puresky','syferfontein_18d_clear_puresky','rustig_koppie_puresky']:J.append((api(a)['hdri']['4k']['hdr']['url'],D+'hdri/'+a+'.hdr'))
with ThreadPoolExecutor(6) as p:list(p.map(lambda x:cu(*x),J))
