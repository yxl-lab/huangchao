"""Make small static OFL subsets for the game and a WOFF2 for the website.
Usage: python3 src/fonts.py path/to/local/font-sources [--web-only]
Requires fonttools[woff]. Both prebuilt UI fonts are included in the repository.
"""
import sys,hashlib
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.varLib.instancer import instantiateVariableFont
root=Path(__file__).resolve().parents[1]
source=Path(sys.argv[1])
sha={'Sans':'a3041811a78c361b1de50f953c805e0244951c21c5bd412f7232ef0d899af0da',
     'Serif':'050080d9255a86808f2945bffac582b31ef32bc36411ce29563b4961670c66f9'}
def build(family,weight,files,path):
    text=''.join(chr(i) for i in range(32,127))+'·，。…—　｜桦林一九九七皇朝录像厅'
    for f in files:text+=f.read_text()
    want={ord(c) for c in text if ord(c)>=32}
    src=source/f'Noto{family}SC.ttf'
    if hashlib.sha256(src.read_bytes()).hexdigest()!=sha[family]:
        raise RuntimeError(f'Different upstream version: {src}')
    f=TTFont(src,recalcTimestamp=False)
    opt=subset.Options()
    opt.name_IDs=['*']
    opt.name_languages=['*']
    sub=subset.Subsetter(options=opt)
    missing=want-set(f.getBestCmap())
    print(path,'unsupported input', ''.join(chr(c) for c in sorted(missing)))
    sub.populate(unicodes=want)
    sub.subset(f)
    f=instantiateVariableFont(f,{'wght':weight},inplace=True)
    label='Huangchao '+family
    for n in f['name'].names:
        v={1:label,2:'Regular',3:label+' '+str(weight),4:label,6:label.replace(' ',''),16:label,17:'Regular'}.get(n.nameID)
        if v:n.string=v.encode(n.getEncoding())
    out=root/path
    out.parent.mkdir(exist_ok=True,parents=True)
    if out.suffix=='.woff2':f.flavor='woff2'
    f.save(out)
    result=TTFont(out)
    assert set(result.getBestCmap()) >= want-missing
    print(len(result.getBestCmap()), 'glyphs',out.stat().st_size,'bytes')
if '--web-only' not in sys.argv:
    for k,w in [('Sans',470),('Serif',640)]:
        build(k,w,(root/'game').glob('*.gd'),f'game/fonts/Hall{k}.ttf')
if (root/'docs/index.html').exists():
    build('Serif',760,[root/'docs/index.html',root/'docs/hall.js'],'docs/type/hall.woff2')
