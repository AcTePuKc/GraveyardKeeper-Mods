"""Reproducible, translation-only optional preview package."""
import argparse, hashlib, json, re, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'release/optional-preview'
VERSION='0.1.0'
TAG='optional-mods-v'+VERSION
NAME='GraveyardKeeper-Optional-Mods-Bulgarian-Preview-'+VERSION+'.zip'
def sha(b): return hashlib.sha256(b).hexdigest()
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d: raise ValueError('Duplicate JSON key '+k)
        d[k]=v
    return d
def load(b): return json.loads(b,object_pairs_hook=unique)
def require(ok,msg):
    if not ok: raise ValueError(msg)
def payload():
    rows=load((P/'manifest.json').read_bytes())
    require(len(rows)==39 and len({r['mod'] for r in rows})==39 and sum(r['keys'] for r in rows)==1160,'Unexpected catalog')
    data={n:(P/n).read_bytes() for n in ['README-BG.txt','Install-OptionalTranslations.ps1']}
    data.update({n:(ROOT/n).read_bytes() for n in ['LICENSE','LICENSE-TRANSLATIONS.md']})
    data['manifest.json']=(json.dumps([{k:v for k,v in r.items() if k!='source'} for r in rows],indent=2)+'\n').encode()
    for r in rows:
        n=r['mod']
        require(re.fullmatch('[A-Za-z0-9]+',n) and n!='GYKConfigurationManager','Bad mod')
        require(r['bg']==n+'.bg.json' and r['en']==n+'.en.json' and r['dll']==n+'.dll','Bad file names')
        path=(ROOT/r['source']).resolve()
        require(path.is_relative_to(ROOT/'mods') and path.name==r['bg'],'Unsafe source path')
        b=path.read_bytes()
        require(sha(b)==r['bg_sha256'],'Hash mismatch '+n)
        values=load(b)
        require(len(values)==r['keys'] and all(isinstance(v,str) and v.strip() for v in values.values()),'Invalid translation '+n)
        data[f'mods/{n}/{n}.bg.json']=b
    return data
def verify(path,tag):
    require(tag==TAG and path.name==NAME,'Wrong release route')
    data=payload()
    with zipfile.ZipFile(path) as z:
        require(sorted(z.namelist())==sorted(data) and z.testzip() is None,'Archive contents mismatch')
        require(all(z.read(n)==b for n,b in data.items()),'Archive payload mismatch')
    print(f'Verified {path.name}: 39 mods, 1160 translations, SHA256 {sha(path.read_bytes())}')
def main():
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest='command',required=True)
    sub.add_parser('package')
    v=sub.add_parser('verify'); v.add_argument('--archive',type=Path,required=True); v.add_argument('--tag',required=True)
    a=p.parse_args()
    if a.command=='package':
        path=ROOT/'build/releases'/NAME
        path.parent.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(path,'w') as z:
            for n,b in sorted(payload().items()):
                i=zipfile.ZipInfo(n,(2026,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; z.writestr(i,b)
        verify(path,TAG)
    else: verify(a.archive,a.tag)
if __name__=='__main__': main()
