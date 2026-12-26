import argparse,collections,hashlib,json,pathlib,random,re,csv
def load(path):
    rows=[json.loads(l) for l in path.open(encoding='utf8')]
    result={r['id']:r for r in rows}
    assert len(rows)==len(result)==150,path
    return result
def tokens(s):
    return collections.Counter(re.findall(r'%\d+|\(\([A-Za-z0-9_]+\)\)|\((?:hp|wskull|cross|d\d+|sci|en|skull|rskull|r|g|b)\)',s))
def bad(s,t):
    return tokens(s)!=tokens(t) or s.count('<')!=t.count('<') or s.count('>')!=t.count('>') or s.count('\n')!=t.count('\n')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('pilot',type=pathlib.Path);a=ap.parse_args();p=a.pilot
    m=json.loads((p/'manifest.json').read_text(encoding='utf8'))
    for fn,k in [('input.jsonl','input_sha256'),('direct-siya.jsonl','direct_sha256')]:
        assert hashlib.sha256((p/fn).read_bytes()).hexdigest()==m[k]
    src=load(p/'input.jsonl'); direct=load(p/'direct-siya.jsonl')
    bg=load(p/'bggpt4.jsonl'); hy=load(p/'hymt3.jsonl'); qa=load(p/'hymt3-qa.jsonl')
    all_versions={'Директен превод':direct,'Hy-MT3 + QA':qa,'BgGPT (чернова)':bg,'Hy-MT3 (чернова)':hy}
    for v in all_versions.values():assert set(v)==set(src)
    stats={}
    for name,v in all_versions.items():
        stats[name]={'technical_mismatch':sum(bad(src[k]['source'],r.get('target','')) for k,r in v.items()),'blank_or_error':sum(not r.get('target','').strip() for r in v.values()),'changed_from_raw':sum(r.get('target')!=hy[k].get('target') for k,r in v.items()) if v is qa else None}
    metrics={x:json.loads((p/(x+'-metrics.json')).read_text(encoding='utf8'))['elapsed_ms'] for x in ('bggpt4','hymt3')}
    out={'stats':stats,'machine_wall_ms':metrics,'qa_changes':sum(qa[k]['target']!=hy[k].get('target') for k in src),'direct_vs_qa_exact':sum(qa[k]['target']==direct[k]['target'] for k in src),'manifest':m}
    (p/'comparison-stats.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
    # Keep order stable within coherent dialogue blocks / item pairs, randomize independently elsewhere.
    data=[]
    for index,(k,r) in enumerate(src.items(),1):
        si=r['source_index'];g=(('intro' if si<=3240 else 'donkey' if si<=3253 else 'morgue' if si<=3285 else 'blacksmith') if r['category']=='dialogue' else 'pair-'+str(index//2 if index%2==0 else (index+1)//2) if r['category']=='items' else k)
        order=['Директен превод','Hy-MT3 + QA'];random.Random(m['input_sha256']+g).shuffle(order)
        data.append({'i':index,'id':k,'category':r['category'],'source':r['source'],'options':[{'name':n,'text':all_versions[n][k]['target']} for n in order]})
    payload=json.dumps(data,ensure_ascii=False).replace('</','<\\/')
    stats_json=json.dumps(out,ensure_ascii=False).replace('</','<\\/')
    template=(pathlib.Path(__file__).parent/'diverse_blind_template.html').read_text(encoding='utf8')
    (p/'comparison-blind.html').write_text(template.replace('DATA_JSON',payload).replace('STATS_JSON',stats_json).replace('TEST_ID',m['input_sha256'][:16]),encoding='utf8')
    with (p/'comparison-all-versions.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f);writer.writerow(['ID','Category','English',*all_versions.keys()])
        for k,r in src.items():writer.writerow([k,r['category'],r['source'],*(v[k].get('target','') for v in all_versions.values())])
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
