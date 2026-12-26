#!/usr/bin/env python3
"""Generate a local blind review for the fixed 100-key menu pilot."""
import argparse, collections, csv, hashlib, html, json, pathlib, random, re
def read(p):
    rows=[json.loads(l) for l in p.open(encoding="utf8")]
    d={r["id"]:r for r in rows}
    assert len(rows)==len(d)==100
    return d
def token(s):
    return collections.Counter(re.findall(r"%\d+|\(\(?[A-Za-z][A-Za-z0-9_]*\)\)?|\{[^{}]+\}|\[[^\]]+\]",s))
def main():
    ap=argparse.ArgumentParser();ap.add_argument("pilot",type=pathlib.Path);args=ap.parse_args()
    p=args.pilot; manifest=json.loads((p/"manifest.json").read_text(encoding="utf8"))
    for n,key in [("input.jsonl","input_sha256"),("direct-siya.jsonl","direct_sha256")]:
        assert hashlib.sha256((p/n).read_bytes()).hexdigest()==manifest[key]
    src=read(p/"input.jsonl")
    versions={n:read(p/f) for n,f in [("Сия","direct-siya.jsonl"),("BgGPT","bggpt4.jsonl"),("Hy-MT3","hymt3.jsonl")]}
    for x in versions.values():assert set(x)==set(src)
    stats={}
    for n,rows in versions.items():
        stats[n]={"records":len(rows),"errors":sum("error" in r for r in rows.values()),
            "blank":sum(not r.get("target","").strip() for r in rows.values()),
            "placeholder_mismatch":sum(token(r.get("target",""))!=token(src[k]["source"]) for k,r in rows.items()),
            "newline_mismatch":sum(r.get("target","").count("\n")!=src[k]["source"].count("\n") for k,r in rows.items()),
            "exact_with_direct":sum(r.get("target","")==versions["Сия"][k]["target"] for k,r in rows.items())}
    stats["BgGPT"]["elapsed_ms"]=json.loads((p/"bggpt4-metrics.json").read_text(encoding="utf8"))["elapsed_ms"]
    stats["Hy-MT3"]["elapsed_ms"]=json.loads((p/"hymt3-metrics.json").read_text(encoding="utf8"))["elapsed_ms"]
    stats["models_equal"]=sum(versions["BgGPT"][k].get("target")==versions["Hy-MT3"][k].get("target") for k in src)
    (p/"comparison-stats.json").write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding="utf8")
    with (p/"comparison.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f);w.writerow(["ID","English","Сия","BgGPT","Hy-MT3"])
        for k,r in src.items():w.writerow([k,r["source"]]+[m[k].get("target",m[k].get("error","")) for m in versions.values()])
    # Deterministic shuffle separately for each row. All data is local, no external resources.
    data=[]
    for idx,(k,r) in enumerate(src.items(),1):
        order=list(versions)
        random.Random("GK-menu-100-2026-12-26-"+k).shuffle(order)
        data.append({"index":idx,"id":k,"source":r["source"],
            "options":[{"model":n,"translation":versions[n][k].get("target","[error]"),
                "flag":token(versions[n][k].get("target",""))!=token(r["source"])} for n in order]})
    payload=json.dumps(data,ensure_ascii=False).replace("</","<\\/")
    statjson=json.dumps(stats,ensure_ascii=False).replace("</","<\\/")
    template=r'''<!doctype html>
<html lang="bg"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Graveyard Keeper — 100 менюта, сляпо сравнение</title>
<style>
:root{color-scheme:dark;--bg:#10151b;--panel:#1b242e;--ink:#eef2f6;--muted:#a5b2be;--line:#344351;--accent:#a6d8b4}
*{box-sizing:border-box}body{margin:0;font:15px/1.5 system-ui,sans-serif;background:var(--bg);color:var(--ink)}
header{padding:28px 24px 18px;max-width:1500px;margin:auto}h1{font-size:25px;margin:0 0 8px}p{margin:5px 0 12px;color:var(--muted)}
.toolbar{position:sticky;top:0;background:#141c24;z-index:5;padding:10px 24px;display:flex;gap:12px;align-items:center;flex-wrap:wrap;border-block:1px solid var(--line)}
button,select,input{font:inherit;color:var(--ink);background:#263643;border:1px solid #476073;border-radius:6px;padding:7px 12px}
button:hover{background:#354c5f;cursor:pointer}button.selected{background:#315d47;border-color:#80cc9b}
#count{color:var(--accent);font-weight:600}#stats{white-space:pre-wrap;margin:12px 24px;padding:14px;background:var(--panel);border-radius:8px}
main{padding:12px 24px;max-width:1500px;margin:auto}.row{border:1px solid var(--line);background:var(--panel);padding:12px;margin-bottom:10px;border-radius:8px}
.key{font:12px Consolas,monospace;color:#94b9d4;overflow-wrap:anywhere}.source{font-weight:600;white-space:pre-wrap;margin:5px 0 10px}
.options{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:9px}.option{display:flex;flex-direction:column;gap:8px;background:#111b24;border:1px solid var(--line);padding:10px;border-radius:6px;white-space:pre-wrap;min-height:74px}
.optlabel{font-size:12px;font-weight:bold;color:#9db0bf}.flag{color:#edaf73}.opttext{flex:1;overflow-wrap:anywhere}
.actions{display:flex;gap:8px;margin-top:8px}.hidden{display:none}
@media(max-width:720px){.options{grid-template-columns:1fr}.toolbar,main,header{padding-inline:12px}}
</style>
<header><h1>Graveyard Keeper — 100 менюта</h1><p>Един и същ английски текст; три независими версии. A/B/C са разбъркани поотделно за всеки ред. Изберете най-добрия вариант или „Равни“, след което разкрийте имената. Няма предварително избран победител.</p></header>
<div class="toolbar"><span id="count">0/100 оценени</span><button id="reveal">Разкрий авторите</button><button id="export">Изтегли оценките (CSV)</button><label><input type="checkbox" id="unrated"> Само неоценени</label><input type="search" id="search" placeholder="Търсене по ключ или текст"></div>
<div id="stats" class="hidden"></div><main id="list"></main>
<script>
const data=DATA_JSON,stats=STATS_JSON, letters=["A","B","C"], storeKey="GK-menu-100-"+ "180f2ea0";
let votes={};try{votes=JSON.parse(localStorage.getItem(storeKey)||"{}")}catch(e){}
let revealed=false;
const list=document.getElementById("list"),count=document.getElementById("count"),statsEl=document.getElementById("stats");
function el(tag,txt,cls){let x=document.createElement(tag);if(txt!==undefined)x.textContent=txt;if(cls)x.className=cls;return x}
function save(){try{localStorage.setItem(storeKey,JSON.stringify(votes))}catch(e){}}
function choose(k,v){if(votes[k]===v)delete votes[k];else votes[k]=v;save();update();if(!document.getElementById("unrated").checked){const row=document.getElementById("row-"+data.findIndex(x=>x.id===k));if(row){for(const b of row.querySelectorAll("button[data-choice]"))b.classList.toggle("selected",votes[k]===b.dataset.choice);return}}render()}
function update(){count.textContent=Object.keys(votes).length+"/100 оценени";if(revealed){const tally={"Сия":0,"BgGPT":0,"Hy-MT3":0,"Равни":0,"Нито един":0};
for(const r of data){let v=votes[r.id];if(v==="tie")tally["Равни"]++;else if(v==="none")tally["Нито един"]++;else if(letters.includes(v))tally[r.options[letters.indexOf(v)].model]++}
statsEl.textContent="Оценки: "+Object.entries(tally).map(([k,v])=>k+": "+v).join(" | ")+"\n\nТехнически проверки (това не е езикова оценка):\n"+["Сия","BgGPT","Hy-MT3"].map(n=>n+": "+stats[n].placeholder_mismatch+" несъответстващи маркера, "+stats[n].newline_mismatch+" несъответстващи нови реда, "+stats[n].errors+" грешки при изпълнение"+(stats[n].elapsed_ms?", "+(stats[n].elapsed_ms/1000).toFixed(1)+" сек.":"")).join("\n")+"\n\nБуквално съвпадение със Сия: BgGPT "+stats.BgGPT.exact_with_direct+"/100, Hy-MT3 "+stats["Hy-MT3"].exact_with_direct+"/100. Между моделите: "+stats.models_equal+"/100."}}
function render(){list.replaceChildren();let q=document.getElementById("search").value.toLowerCase();for(let i=0;i<data.length;i++){const r=data[i];if(document.getElementById("unrated").checked&&votes[r.id])continue;if(q&&!JSON.stringify(r).toLowerCase().includes(q))continue;
const row=el("section",undefined,"row");row.id="row-"+i;row.append(el("div",r.index+". "+r.id,"key"),el("div",r.source,"source"));let opts=el("div",undefined,"options");
r.options.forEach((o,j)=>{let box=el("div",undefined,"option"),label=el("span",letters[j]+(revealed?" — "+o.model:""),"optlabel");box.append(label,el("div",o.translation,"opttext"));if(revealed&&o.flag)box.append(el("span","⚠ Маркерът се различава","flag"));let b=el("button","Избери "+letters[j]);b.dataset.choice=letters[j];b.classList.toggle("selected",votes[r.id]===letters[j]);b.onclick=()=>choose(r.id,letters[j]);box.append(b);opts.append(box)});row.append(opts);let actions=el("div",undefined,"actions");for(const [v,t] of [["tie","Равни"],["none","Нито един"]]){let b=el("button",t);b.dataset.choice=v;b.classList.toggle("selected",votes[r.id]===v);b.onclick=()=>choose(r.id,v);actions.append(b)}row.append(actions);list.append(row)}update()}
document.getElementById("reveal").onclick=()=>{revealed=!revealed;document.getElementById("reveal").textContent=revealed?"Скрий авторите":"Разкрий авторите";statsEl.classList.toggle("hidden",!revealed);render()};
document.getElementById("unrated").onchange=render;document.getElementById("search").oninput=render;
document.getElementById("export").onclick=()=>{function quote(s){return '"'+String(s??"").replaceAll('"','""')+'"'}let s="ID,Choice,Author,A,B,C\r\n";for(const r of data){let choice=votes[r.id]||"",author=letters.includes(choice)?r.options[letters.indexOf(choice)].model:choice;s+=[r.id,choice,author,...r.options.map(o=>o.model)].map(quote).join(",")+"\r\n"}let url=URL.createObjectURL(new Blob(["\ufeff"+s],{type:"text/csv"}));let a=document.createElement("a");a.href=url;a.download="GK-menu-100-ratings.csv";a.click();URL.revokeObjectURL(url)};
render();
</script></html>'''
    (p/"comparison.html").write_text(template.replace("DATA_JSON",payload).replace("STATS_JSON",statjson),encoding="utf8")
    print(json.dumps(stats,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
