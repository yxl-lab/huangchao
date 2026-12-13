"""Offline provenance audit. Run 'python3 -B src/ledger.py --check' to verify.

Only licenses/assets.csv is written in refresh mode. No import of art scripts,
no engine, no network access. Copied source files are parsed as text only.
"""
import argparse
import ast
import csv
import hashlib
import io
import json
from pathlib import Path
import wave
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT/'licenses/assets.csv'
MODELS = ROOT/'game/models'
SIGNS = ROOT/'assets/signs'
ORIGINS = ROOT/'src/origins'
FIELDS = ['路径','使用范围','来源类别','作者工具或项目链接','原始链接','字节','SHA256']
AUDIO = {'hall','feature','tape','radio','wind','rail','door','click','step','step2','step3','step4'}
SHADOW = {'groundshade.png','uppershade.png'}
PAINT = {'cinema.png','falls.png'}
KEEP = ['audio.py','materials.py','flora_atlas.py','requirements.txt']


def require(condition, reason):
    if not condition:
        raise ValueError(str(reason))


def path_for(p):
    return p.relative_to(ROOT).as_posix()


def digest(path, algorithm='sha256'):
    h=hashlib.new(algorithm)
    with path.open('rb') as f:
        for part in iter(lambda: f.read(1024*256),b''):
            h.update(part)
    return h.hexdigest()


def texture_map():
    # Read the literal dictionary even with the original parent project absent.
    f=ORIGINS/'materials.py'
    for stmt in ast.parse(f.read_text(encoding='utf-8')).body:
        if isinstance(stmt,ast.Assign) and getattr(stmt.targets[0],'id','')=='textures':
            return {v.arg:ast.literal_eval(v.value) for v in stmt.value.keywords}
    raise ValueError('没有找到贴图名称表')


def image_source(name):
    if name in PAINT:
        return 'AI 生成原画','OpenAI ImageGen · 本次制作独立生成'
    if name in SHADOW:
        return '程序烘焙','src/groundlight.py'
    if name=='flora_autumn.png':
        return '桦林主工程程序图集','src/origins/flora_atlas.py'
    for prefix,script in [('used_','used'),('vshop_','vshop_art'),('loft_','loft_art')]:
        if name.startswith(prefix):
            return '原创绘制和排印','src/'+script+'.py'
    if name.startswith('sign') or name in ('paper.png','pool.png','notice.png','spines.png','launch.png'):
        return '原创绘制和排印','src/prints.py'
    raise ValueError('需人工补充图片来源 '+name)


def inventory():
    old=ROOT.parent/'licenses/assets.csv'
    parent={}
    if old.is_file():
        with old.open(encoding='utf-8-sig',newline='') as f:
            parent={r['路径']:r for r in csv.DictReader(f)}
    table={}
    def add(p,scope,typ,src,link='',inherited=False):
        name=path_for(p)
        require(name not in table,'重复路径 '+name)
        require(p.is_file() and p.stat().st_size,'缺失或空文件 '+name)
        if src.startswith('src/'):
            require((ROOT/src).is_file(),'缺生成脚本 '+src)
        sha=digest(p)
        if inherited and parent:
            require(name in parent and parent[name]['SHA256']==sha,'上级摘要不同 '+name)
            if typ=='CC0':
                require(parent[name]['来源类别']=='CC0' and parent[name]['原始链接']==link
                        and parent[name]['作者工具或项目链接']==src,'上级来源不同 '+name)
        table[name]=(name,scope,typ,src,link,p.stat().st_size,sha)
        return sha

    for name in KEEP:
        path=ORIGINS/name
        sha=add(path,'参考源码','桦林主工程原创脚本' if name.endswith('.py') else '构建依赖记录','../src/'+name)
        if (ROOT.parent/'src'/name).is_file():
            require(digest(ROOT.parent/'src'/name)==sha,'原脚本不同 '+name)

    gltf=MODELS/'hall.gltf'
    scene=json.loads(gltf.read_bytes())
    require(scene['asset']['version']=='2.0','需要 glTF 2.0')
    require(scene['nodes'] and scene['meshes'] and scene['materials'],'空场景')
    require(len(scene['buffers'])==1 and scene['buffers'][0]['uri']=='hall.bin','二进制引用不符')
    size=(MODELS/'hall.bin').stat().st_size
    require(size==scene['buffers'][0]['byteLength'],'缓冲区长度不符')
    for v in scene['bufferViews']:
        require(v['buffer']==0 and 0<=v.get('byteOffset',0)<=size-v['byteLength'],'越界缓冲区')
    refs={r['uri'] for r in scene['images']}
    for name in refs:
        require(Path(name).name==name and (MODELS/name).is_file(),'缺少 glTF 贴图 '+name)
    for f in [gltf,MODELS/'hall.bin']:
        add(f,'场景导入','原创三维几何','src/hall.py')
    for script in ['craft','bikes','tapelib','vshop','loft','patina','used','groundlight','scene']:
        require((ROOT/'src'/(script+'.py')).is_file(),'缺少建模源码 '+script)

    slugs=texture_map()
    meta={}
    for p in sorted((ROOT/'assets/pbr').glob('*.json')):
        meta[p.stem]=json.loads(p.read_bytes())
        add(p,'材料索引' if p.stem in slugs.values() else '未选用索引','Poly Haven 元数据',
            'https://polyhaven.com/a/'+p.stem,'https://api.polyhaven.com/files/'+p.stem)
    stripped={r['name']:r for r in json.loads((ROOT/'licenses/texture-metadata.json').read_text())}
    for p in sorted(MODELS.glob('*.jpg')):
        name=p.stem
        role='Diffuse'
        if name.endswith(('_n','_r')):
            role={'_n':'nor_gl','_r':'Rough'}[name[-2:]]
            name=name[:-2]
        slug=slugs[name]
        legacy=digest(p,'md5')
        if p.name in stripped and digest(p)==stripped[p.name]['clean_sha256']:
            # Metadata-only removal recorded separately from the upstream MD5.
            legacy=stripped[p.name]['original_md5']
        sources=[obj['jpg'] for obj in meta[slug][role].values()
                 if obj.get('jpg',{}).get('md5')==legacy]
        require(len(sources)==1,'贴图与源文件元数据不匹配 '+p.name)
        add(p,'场景贴图' if p.name in refs else '备用贴图','CC0',
            'https://polyhaven.com/a/'+slug,sources[0]['url'],True)

    originals={}
    for p in sorted(SIGNS.glob('*.png')):
        used=p.name in refs or p.name in SHADOW
        originals[p.name]=add(p,'制作用源图' if used else '备用源图',*image_source(p.name))
    for p in sorted(MODELS.glob('*.png')):
        kind,script=image_source(p.name)
        usage='场景贴图' if p.name in refs else '着色器地面遮蔽' if p.name in SHADOW else '备用贴图'
        sha=add(p,usage,kind,script,inherited=(p.name=='flora_autumn.png'))
        require(originals.get(p.name)==sha,'源图与模型文件不同 '+p.name)
    for img in refs|SHADOW:
        require('game/models/'+img in table,'贴图未归档 '+img)
    require(PAINT<=refs,'缺少原画')
    add(ROOT/'game/launch.png','启动画面',*image_source('launch.png'))
    add(ROOT/'assets/Huangchao.icns','应用图标','原创图标','src/prints.py')

    wavs=sorted((ROOT/'game/audio').glob('*.wav'))
    require({p.stem for p in wavs}==AUDIO,'音频清单变动，请同时核对 sound.gd')
    sound=(ROOT/'game/sound.gd').read_text(encoding='utf-8')
    for p in wavs:
        require('"'+p.stem+'"' in sound or "'"+p.stem+"'" in sound,'声音未引用 '+p.name)
        with wave.open(str(p),'rb') as f:
            require(f.getparams()[:3]==(1,2,32000) and f.getcomptype()=='NONE',p.name)
            require(f.getnframes()>0,p.name)
        own=p.stem in ('feature','hall','tape')
        add(p,'空间音频','原创合成' if own else '桦林主工程原创合成',
            'src/cinema_sound.py' if own else 'src/origins/audio.py',inherited=not own)
    for name in ['hall_data','upper','tour','views']:
        p=ROOT/'game'/(name+'.json')
        require(json.loads(p.read_bytes()),'空配置 '+name)
        auto=name in ('hall_data','upper')
        add(p,'楼层碰撞' if auto else '机位与导览','原创几何数据' if auto else '原创配置',
            'src/hall.py' if auto else '手工配置 · game/main.gd 读取')
    for name in ['film','tile','speck']:
        p=ROOT/'game'/(name+'.gdshader')
        add(p,'实时着色器','原创程序','手写着色器 · game/lighting.gd 调用')
    for family in ('Sans','Serif'):
        add(ROOT/'game/fonts'/('Hall'+family+'.ttf'),'界面字体','OFL 1.1',
            'src/fonts.py','https://github.com/google/fonts/tree/main/ofl/noto'+family.lower()+'sc')
    blend=ROOT/'blender/皇朝录像厅.blend'
    if blend.is_file():
        add(blend,'离线编辑工程','项目合成工程','src/scene.py')
    tally=Counter(r[1] for r in table.values())
    print(len(scene['nodes']),'nodes,',len(scene['materials']),'materials,',len(refs),'glTF images')
    print(len(table),'records,',sum(r[2]=='CC0' for r in table.values()),'CC0 JPGs',
          'with parent hashes' if parent else 'with local metadata only')
    print(dict(tally))
    return [table[key] for key in sorted(table)]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='只读核验现有清单，不覆盖')
    args=parser.parse_args()
    rows=inventory()
    buf=io.StringIO(newline='')
    w=csv.writer(buf)
    w.writerow(FIELDS);w.writerows(rows)
    data=buf.getvalue().encode('utf-8-sig')
    if args.check:
        require(BOOK.read_bytes()==data,'清单与当前工程不同，请核查后刷新')
        print('Verified',BOOK.name)
    else:
        BOOK.write_bytes(data)
        print('Wrote',BOOK.name)


if __name__=='__main__':
    main()
