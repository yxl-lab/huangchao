"""Export source and evaluation data without local caches or personal source briefs."""
import hashlib, zipfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
dest=root/'dist/Huangchao-source.zip'
entries=[*root.glob('*.md'),*root.glob('*.command'),root/'env.sh',root/'.gitignore',root/'LICENSE']
for folder in ('assets','blender','game','licenses','qa','research','src','tools','docs'):
    for f in (root/folder).rglob('*'):
        if f.is_symlink() or not f.is_file() or {'.godot','__pycache__','.DS_Store','Godot.app','brief'} & set(f.relative_to(root).parts):continue
        if f.name in {'macos.zip','checkv.log','run.log.old','run_menu.png'} or f.suffix in {'.tpz','.blend1','.pyc'}:continue
        if f==root/'qa/run.log':continue
        entries.append(f)
with zipfile.ZipFile(dest,'w') as z:
    for f in sorted(entries):
        method=zipfile.ZIP_STORED if f.suffix in ('.jpg','.png','.blend','.icns','.mp4') else zipfile.ZIP_DEFLATED
        z.write(f,str(Path('video_hall')/f.relative_to(root)),compress_type=method,compresslevel=2)
with zipfile.ZipFile(dest) as z:
    assert not z.testzip()
    for entry in ('README.md','game/project.godot','game/models/hall.gltf','blender/皇朝录像厅.blend','qa/summary.json','qa/皇朝录像厅·审片.html','qa/皇朝录像厅_实机漫游.mp4','qa/上下层平面.svg'):
        assert 'video_hall/'+entry in z.namelist()
    print(len(z.namelist()),'entries verified')
digest=hashlib.sha256()
with dest.open('rb') as f:
    for b in iter(lambda:f.read(1048576),b''):digest.update(b)
(dest.parent/'SOURCE-SHA256.txt').write_text(digest.hexdigest()+'  '+dest.name+'\n')
print(dest,dest.stat().st_size)
