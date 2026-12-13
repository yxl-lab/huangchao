from pathlib import Path
import subprocess,json,hashlib,concurrent.futures
root=Path(__file__).resolve().parents[1]
base=root/'game'/'models'
textures=dict(brick='red_brick_03', brick2='factory_brick',concrete='concrete_wall_004',street='worn_asphalt',plaster='white_plaster_02',wood='plywood',iron='corrugated_iron_02',fabric='rough_linen',woodbark='chinese_hackberry_bark',floor='concrete_floor_worn_02',ground='park_dirt',gravel='gravel_floor_02',rust='metal_plate',green='green_metal_rust',lane='cracked_concrete_02')
def get(url,dest):
 if not dest.exists(): subprocess.run(['curl','--retry','2','-fsSL','--max-time','80',url,'-o',str(dest)],check=True)
def fetch(pair):
 name,slug=pair
 meta=root/'assets'/'pbr'/(slug+'.json')
 try:
  get('https://api.polyhaven.com/files/'+slug,meta)
  data=json.loads(meta.read_bytes())
  res='2k' if name in ['brick','street','ground','lane'] else '1k'
  for role,suf in [('Diffuse',''),('nor_gl','_n'),('Rough','_r')]:
   if role not in data: print(slug,list(data));continue
   item=data[role][res]['jpg']
   dest=base/(name+suf+'.jpg')
   get(item['url'],dest)
   assert hashlib.md5(dest.read_bytes()).hexdigest()==item['md5']
  print(name,'ready')
 except Exception as e: print(name,e)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(6) as pool: list(pool.map(fetch,textures.items()))
