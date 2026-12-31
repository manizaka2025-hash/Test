import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
D='/tmp/claude-0/s/336577718465/scratchpad/ph/'
def cu(u,o):
    os.makedirs(os.path.dirname(o),exist_ok=True)
    r=subprocess.run(['curl','-sS','-f','-m','120','--retry','2','-o',o,u],capture_output=True,text=True)
    if r.returncode:print('FAIL',u,r.stderr[:150])
def api(a):return json.loads(subprocess.run(['curl','-sS','-m','40','https://api.polyhaven.com/files/'+a],capture_output=True,text=True).stdout)
J=[]
for a in ['boulder_01','namaqualand_boulder_02','namaqualand_boulder_03','namaqualand_boulder_04','namaqualand_boulder_05','namaqualand_boulder_06','rock_07','rock_09','namaqualand_rocks_01','rock_moss_set_01']:
    g=api(a)['gltf']['1k']['gltf'];J.append((g['url'],D+a+'/'+a+'.gltf'))
    for p,i in g['include'].items():J.append((i['url'],D+a+'/'+p))
for a in ['snow_02','snow_field_aerial','snow_01']:
    d=api(a)
    for k in('Diffuse','Displacement','nor_gl'):
        J.append((d[k]['2k']['jpg']['url'],D+a+'/'+k+'.jpg'))
for a in ['snow_field_2_puresky','snow_field_puresky','snow_field','kloofendal_48d_partly_cloudy_puresky']:
    J.append((api(a)['hdri']['2k']['hdr']['url'],D+'hdri/'+a+'.hdr'))
with ThreadPoolExecutor(6) as p:list(p.map(lambda x:cu(*x),J))
