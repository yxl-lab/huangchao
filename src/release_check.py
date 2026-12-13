"""Reconcile release hashes, model assets, tour evidence, logs and local review links."""
import pathlib,json,zipfile,hashlib,csv,subprocess,re,wave,plistlib
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote,urlsplit
home=Path(__file__).resolve().parents[1]
qa=home/'qa'
dist=home/'dist'
def file_hash(f):
    h=hashlib.sha256()
    with f.open('rb') as src:
        for block in iter(lambda:src.read(524288),b''):h.update(block)
    return h.hexdigest()
def read(name):
    return (qa/name).read_text()
def ok(cond,reason):
    if not cond:raise RuntimeError(reason)
app=dist/'Huangchao.app/Contents'
build=plistlib.loads((app/'Info.plist').read_bytes())
print('App build',build['CFBundleShortVersionString'],build['CFBundleVersion'])
data=json.loads(read('summary.json'))
expected=data['pack_sha256']
ok(expected==read('release.sha256').split()[0]==file_hash(app/'Resources/Huangchao.pck'),'pack hashes do not match')
subprocess.run(['codesign','--verify','--strict','--deep',str(app.parent)],check=True)
archive=dist/'Huangchao-macOS-arm64.zip'
ok(file_hash(archive)==(dist/'APP-SHA256.txt').read_text().split()[0],'archive hash')
with zipfile.ZipFile(archive) as app_zip:
    ok(app_zip.testzip()==None,'app zip')
    files=[p for p in app.rglob('*') if p.is_file()]
    for f in files:
        h=hashlib.sha256()
        with app_zip.open(str(f.relative_to(dist))) as src:
            for block in iter(lambda:src.read(1048576),b''):h.update(block)
        ok(file_hash(f)==h.hexdigest(),str(f))
    print(len(files),'files in signed app match the zip')
with (home/'licenses/assets.csv').open(encoding='utf-8-sig') as f:
    table=list(csv.reader(f))
    print(len(table)-1,'asset entries, including metadata and source maps')
scene=home/'game/models/hall.gltf'
g=json.loads(scene.read_bytes())
for f in g['buffers']+g['images']:ok((scene.parent/f['uri']).exists(),f['uri'])
ok(g['buffers'][0]['byteLength']==scene.with_suffix('.bin').stat().st_size,'mesh binary')
for f in (home/'game/audio').glob('*.wav'):
    with wave.open(str(f)) as sound:ok(sound.getnframes()>0,f)
for f in (home/'game').glob('*.json'):
    if f.name in ['hall_data.json','upper.json','views.json','tour.json']:ok(file_hash(f)[:16] in read('check_path.txt'),f)
for ext in ['.gltf','.bin']:ok(file_hash(scene.with_suffix(ext))[:16] in read('check_path.txt'),ext)
print(len(g['nodes']),'meshes',len(g['materials']),'materials',len(g['images']),'textures')
for f in ['Final.log','actions.log','angles/run.log','inputs.log','capture.log','endurance.log','smooth.log','readback.log']:
    s=read(f)
    ok(not any(term in s for term in ['ERROR:','SCRIPT ERROR','BLOCKED','legal false','instances leaked','FAIL ']),f)
ok('CHECK_END 2 true' in read('actions.log') and 'INPUTS_END failed=false' in read('inputs.log'),'controllers')
ok('ANGLES_END count=8' in read('angles/run.log') and len(list((qa/'angles').glob('*.png')))==8,'angles')
ok(len(re.findall(r'^SHOT ',read('Final.log'),re.M))==14,'standard views')
ok(data['endurance']['elapsed_s']>=600 and data['endurance']['cycles']>=1 and data['smooth']['elapsed_s']>=55,'lengths')
ok('maps missing: []' in read('readback.log'),'blender pack')
ok('PORTABLE_REBUILD_OK' in read('rebuild.log'),'rebuild')
ok('9 jump points' in read('pagecheck.log'),'review page')
with (qa/'capture.csv').open() as f:rows=list(csv.DictReader(f))
ok(60<=float(rows[-1]['elapsed_s'])<=90 and int(rows[-1]['cycle'])>0,'capture duration / cycle')
trace=json.loads(read('位置记录.js').strip().removeprefix('window.walkLog=').removesuffix(';'))
ok(len(trace['samples'])==len(rows) and abs(trace['samples'][-1][0]-float(rows[-1]['elapsed_s']))<.001,'sync trace')
print('Input, screenshot, route, capture, map and readback checks passed')
def link(doc,path):
    u=urlsplit(path)
    if u.scheme or not u.path:return
    ok((doc.parent/unquote(u.path)).exists(),f'{doc.name} → {path}')
class Reader(HTMLParser):
    def handle_starttag(self,tag,attr):
        for k,v in attr:
            if k in ['href','src'] and v:link(doc,v)
for folder in [home,home/'research',home/'licenses',qa]:
    for doc in folder.glob('*.md'):
        for u in re.findall(r'\]\(([^)]*)\)',doc.read_text()):link(doc,u)
for doc in qa.glob('*.html'):
    parser=Reader();parser.feed(doc.read_text());parser.close()
print('Local links verified')
