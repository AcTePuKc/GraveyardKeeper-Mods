"""Save a complete directly-authored batch; stdin lines are index|translation|optional uncertainty note."""
import argparse,json,pathlib,sys,collections
from build_production_labels import rows,tokens
def main():
    ap=argparse.ArgumentParser();ap.add_argument('input',type=pathlib.Path);args=ap.parse_args()
    src=rows(args.input);draft={}
    for l in sys.stdin.read().splitlines():
        if not l.strip():continue
        x=l.split('|',2);idx=int(x[0]);v=x[1].replace('\\n','\n').replace('\\t','\t').replace('[[BACKSLASH_T]]','\\t').replace('[[BACKSLASH_N]]','\\n')
        if idx in draft:raise ValueError(f"Duplicate index {idx}")
        draft[idx]=(v,x[2] if len(x)>2 else '')
    expected={r['source_index'] for r in src}
    if set(draft)!=expected:raise ValueError(f"Missing: {expected-set(draft)}; unexpected: {set(draft)-expected}")
    out=[]
    for r in src:
        v,note=draft[r['source_index']];s=r['source']
        if not v.strip() or tokens(v)!=tokens(s) or any(s.count(k)!=v.count(k) for k in ('<','>','\n','\r','\t')):
            raise ValueError(f"Markup/whitespace/empty target: {r['id']!r}, {tokens(s)} != {tokens(v)}")
        out.append({'id':r['id'],'target':v,'status':'in_game' if note else 'reviewed','origin':'direct-siya','note':note})
    dst=args.input.with_name(args.input.name.replace('-input','-direct'))
    if dst==args.input:raise ValueError("Expected frozen input filename")
    with dst.open('x',encoding='utf8',newline='\n') as f:
        for r in out:f.write(json.dumps(r,ensure_ascii=False)+'\n')
    print(f"Completed {dst.name}: {len(out)}; {dict(collections.Counter(r['status'] for r in out))}")
if __name__=='__main__':main()