"""Integrate the dedicated long-wheelbase model into the W463 collection."""
import sys,json,subprocess,tempfile,shutil,zipfile
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent
KEY='w463_g500_2008'
def fit(stage, dest):
    cfg=json.loads((ROOT/'pack.json').read_text())
    tag=cfg['id']
    single=json.loads((ROOT/'g500/pack.json').read_text())['id']
    def put(p,b):
        p.parent.mkdir(exist_ok=True,parents=True)
        p.write_bytes(b)
    def events(b):
        return b.replace(single.encode(),tag.encode()).replace(('v'+tag+'_').encode(),('v'+tag+'_g500_').encode())
    for f in (stage/KEY).iterdir():
        b=f.read_bytes()
        if f.suffix=='.nmf':
            assert b.count(('Enamel_'+single).encode())==1
            b=b.replace(('Enamel_'+single).encode(),('Enamel_'+tag).encode())
        if f.suffix=='.mtl':
            b=b.replace(single.encode(),tag.encode()).replace(b'../textures/',b'../textures/g500_')
        if f.name=='custom_params.ini': b=events(b)
        put(dest/KEY/f.name,b)
    for folder in ['textures','sounds']:
        for f in (stage/folder).iterdir():
            put(dest/folder/('g500_'+f.name),f.read_bytes())
    snd=dest/'customsounds3d.ini'
    base=snd.read_bytes().split(b'$END')[0].split(('$EVENT3D v'+tag+'_g500_').encode())[0].rstrip()
    extra=events((stage/snd.name).read_bytes()).replace(b'sounds/',b'sounds/g500_')
    put(snd,base+b'\n\n'+extra)
    for path in ['masters/'+KEY+'.zip','views/'+KEY+'.jpg']:
        put(dest/'production'/path,(stage/'production'/path).read_bytes())
    cars=list(cfg['vehicles'])
    pos=cars.index(KEY)
    cols=min(4,max(1,round(len(cars)**.5)))
    w=1280//cols
    cover=Image.open(dest/'previewimage.png').convert('RGB')
    tile=Image.open(stage/'previewimage.png').convert('RGB')
    cover.paste(tile.resize((w-2,w//2-2),Image.Resampling.LANCZOS),((pos%cols)*w,(pos//cols)*(w//2)))
    cover.save(dest/'previewimage.png')
def build():
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable,str(ROOT/'g500/build.py')],cwd=tmp,check=True)
        fit(Path(tmp),Path.cwd())
