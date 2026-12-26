"""Validate partial Bulgarian localization and emit the native labels format."""
import argparse, collections, hashlib, json, pathlib, re
ICONS = frozenset("slv gld brz wskull happy rskull skull b cross wr g r rel faith hp en speak sci fame marketing pntgrm refugee_happiness_filler refugee_happiness_slot refugee_happiness refugee_water gratitude_points soul_zone_capacity tavern x2".split()) | {"gratitude points"} | {f"d{i}" for i in range(1,7)}
ICON_RE=re.compile(r"\(\([A-Za-z0-9_ ]+\)\)|\([A-Za-z0-9_ ]+\)")
def tokens(text):
    result=collections.Counter(re.findall(r"%\d+",text))
    for match in ICON_RE.finditer(text):
        token=match.group()
        if token.strip("()") in ICONS:result[token]+=1
    if text.count("(*)"):result["(*)"]+=text.count("(*)")
    return result
# Native BMSymbol sequence (gratitude_points) is registered against techpoint_drop_smile.
# English has a source typo in this one label; do not generalize this exception.
def expected_tokens(key,source):
    if key == "b_grat_points_incr_d":
        source=source.replace("(gratitude points)","(gratitude_points)")
    return tokens(source)

def encode(text):
    return text.replace("\\","\\\\").replace("\n","\\n").replace("\r","\\r").replace("\t","\\t")
def rows(path):
    with path.open(encoding="utf-8") as f:return [json.loads(line) for line in f]
def main():
    ap=argparse.ArgumentParser();ap.add_argument("work",type=pathlib.Path);ap.add_argument("output",type=pathlib.Path);args=ap.parse_args()
    source=rows(args.work/"source"/"source-and-references.jsonl")
    src={r["id"]:r["source"] for r in source}
    if len(src)!=len(source):raise ValueError("Duplicate source keys")
    alias={item[0] for item in json.loads((args.work/"source"/"aliases.json").read_text(encoding="utf-8"))}
    prod=args.work/"production";files=sorted(prod.glob("batch-*-pilot-reconciled.jsonl"))+sorted(prod.glob("batch-*-direct.jsonl"))
    target={};flags=[];issues=[]
    for f in files:
        for r in rows(f):
            k=r["id"];v=r["target"]
            if k in target or k not in src or k in alias or not src[k].strip() or not v.strip() or any(x in k for x in ("\t","\r","\n")):
                raise ValueError(f"Invalid, repeated, empty or shadowed key: {k!r}")
            original=src[k]
            if tokens(v)!=expected_tokens(k,original):issues.append((k,"markers",dict(expected_tokens(k,original)),dict(tokens(v))))
            if (original.count("<"),original.count(">"))!=(v.count("<"),v.count(">")):issues.append((k,"highlight_count"))
            if any(original.count(x)!=v.count(x) for x in ("\n","\r","\t",r"\n",r"\r",r"\t")):issues.append((k,"whitespace_or_escape_count"))
            if r["status"] not in ("reviewed","in_game","review"):raise ValueError("Invalid review status")
            if r["status"]!="reviewed":flags.append({"id":k,"status":r["status"],"note":r["note"]})
            target[k]=r
    if issues:raise ValueError(json.dumps(issues,ensure_ascii=False))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("w",encoding="utf-8",newline="\n") as f:
        for k in src:
            if k in target:f.write(k+"\t"+encode(target[k]["target"])+"\n")
    report={"count":len(target),"nonempty_source":sum(bool(s.strip()) for s in src.values()),"source_entries":len(src),"shadowed_skipped":len(set(src)&alias),"status":dict(collections.Counter(r["status"] for r in target.values())),"structural_issues":0,"sha256":hashlib.sha256(args.output.read_bytes()).hexdigest(),"input_files":[{"file":f.name,"sha256":hashlib.sha256(f.read_bytes()).hexdigest()} for f in files],"review_queue":flags}
    (args.output.parent/"qa-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k not in ("review_queue","input_files")},ensure_ascii=False))
if __name__=="__main__":main()