import argparse, hashlib, json, re, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
META = ROOT / "localization/bg/metadata.json"
PREFIX = "BepInEx/plugins/AcTePuKc Graveyard Keeper Bulgarian Localization/"
DLL, LABELS, README = PREFIX+"GraveyardKeeperBulgarianLocalization.dll", PREFIX+"translations/labels.txt", "README-BG.txt"
def require(test,msg):
    if not test: raise ValueError(msg)
def sha(data): return hashlib.sha256(data).hexdigest()
def verify(archive,m,tag):
    require(tag=="v"+m["version"],"Tag/version mismatch")
    require(archive.name=="GraveyardKeeper-Bulgarian-"+m["version"]+".zip","Wrong archive name")
    require(sha(archive.read_bytes())==m["archiveSHA256"],"Archive hash mismatch")
    with zipfile.ZipFile(archive) as z:
        require(sorted(z.namelist())==sorted([DLL,LABELS,README]) and z.testzip() is None,"Unexpected or corrupt entries")
        require(sha(z.read(DLL))==m["dllSHA256"],"DLL hash mismatch")
        require(sha(z.read(LABELS))==m["sha256"],"Labels hash mismatch")
        require(z.read(README)==(ROOT/"release/README-BASE-BG.txt").read_bytes(),"Readme mismatch")
    print("Verified", archive.name, m["eligibleTranslatedKeys"],"labels")
def main():
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest="command",required=True)
    a=sub.add_parser("package"); a.add_argument("--dll",type=Path,required=True)
    a=sub.add_parser("verify"); a.add_argument("--archive",type=Path,required=True); a.add_argument("--tag",required=True)
    args=p.parse_args()
    m=json.loads(META.read_text(encoding="utf-8"))
    require(re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+",m["version"]),"Invalid version")
    labels=(ROOT/"localization/bg/labels.txt").read_bytes()
    require(sha(labels)==m["sha256"],"Tracked labels mismatch")
    if args.command=="package":
        dll=args.dll.read_bytes()
        require(dll.startswith(b"MZ") and m["version"].encode("utf-16-le") in dll,"Invalid DLL/version")
        archive=ROOT/"build/releases"/("GraveyardKeeper-Bulgarian-"+m["version"]+".zip")
        archive.parent.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(archive,"w") as z:
            for name,data in [(DLL,dll),(LABELS,labels),(README,(ROOT/"release/README-BASE-BG.txt").read_bytes())]:
                entry=zipfile.ZipInfo(name,date_time=(2026,1,1,0,0,0)); entry.compress_type=zipfile.ZIP_DEFLATED
                z.writestr(entry,data)
        m["dllSHA256"]=sha(dll); m["archiveSHA256"]=sha(archive.read_bytes())
        META.write_text(json.dumps(m,indent=2)+"\n",encoding="utf-8")
        verify(archive,m,"v"+m["version"])
    else:
        verify(args.archive,m,args.tag)
if __name__=="__main__": main()
