"""Freeze the next nonempty, unshadowed, untranslated source keys."""
import argparse,json,pathlib,re,hashlib
from build_production_labels import rows
def main():
    ap=argparse.ArgumentParser();ap.add_argument('work',type=pathlib.Path);ap.add_argument('--size',type=int,default=200);args=ap.parse_args()
    if not 1<=args.size<=250:raise ValueError("Batch size must be 1-250")
    p=args.work/'production';src=rows(args.work/'source/source-and-references.jsonl')
    shadow={x[0] for x in json.loads((args.work/'source/aliases.json').read_text(encoding='utf8'))}
    files=sorted(p.glob('batch-*-pilot-reconciled.jsonl'))+sorted(p.glob('batch-*-direct.jsonl'))
    old={r['id'] for file in files for r in rows(file)}
    eligible=[dict(r,source_index=i) for i,r in enumerate(src) if r['id'] not in shadow and r['source'].strip()]
    pending=[f for f in p.glob('batch-*-input.jsonl') if not f.with_name(f.name.replace('-input','-direct')).exists()]
    if len(pending)>1:raise ValueError(f"Multiple pending batches: {pending}")
    if pending:
        out=pending[0];batch=rows(out)
        assert not any(r['id'] in old or r['id'] in shadow for r in batch)
    else:
        num=max(int(re.search(r'batch-(\d+)',f.name).group(1)) for f in files)+1
        batch=[r for r in eligible if r['id'] not in old][:args.size]
        if not batch:
            print(f"COMPLETE {len(old)}/{len(eligible)} eligible keys.");return
        out=p/f'batch-{num:03d}-input.jsonl'
        with out.open('x',encoding='utf8',newline='\n') as f:
            for r in batch:f.write(json.dumps(r,ensure_ascii=False)+'\n')
    print(f"INPUT {out.name}, {len(batch)} entries; translated {len(old)}/{len(eligible)}; sha256 {hashlib.sha256(out.read_bytes()).hexdigest()}")
    for r in batch:
        print(r['source_index'],r['id'],repr(r['source']),'| RU:',r['references'].get('ru'),'| FR:',r['references'].get('fr'))
if __name__=='__main__':main()