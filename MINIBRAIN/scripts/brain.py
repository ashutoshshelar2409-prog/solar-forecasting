"""Local MINIBRAIN utilities. Python 3.10+ with no third-party dependencies."""
from pathlib import Path
from datetime import datetime, timezone
import argparse, hashlib, json, re, sys

ROOT = Path(__file__).resolve().parents[1]
def check(condition, message):
    if not condition:
        raise ValueError(message)

def read(name):
    p = (ROOT / name).resolve()
    check(p.is_relative_to(ROOT), "Out-of-scope source")
    return p.read_text(encoding="utf8")

def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()

def validate(cfg):
    check(cfg["version"] and cfg["profiles"], "Invalid configuration")
    for name in cfg["required"]:
        check(read(name).strip(), "Empty file " + name)
    for names in cfg["profiles"].values():
        for name in names:
            check(name.endswith(".md") and name in cfg["required"], "Unlisted source " + name)
    check(len(cfg["rules"]) == len(set(cfg["rules"])), "Repeated ID in configuration")
    seen = []
    count = 0
    for p in ROOT.rglob("*"):
        rel = p.relative_to(ROOT)
        if set(rel.parts) & {".git","private","bundles","__pycache__"}:
            continue
        if p.suffix not in (".md",".json",".code-workspace",".py"):
            continue
        t = read(rel)
        if p.suffix in (".json",".code-workspace"):
            json.loads(t)
        if p.suffix == ".md":
            check(t.startswith("# "), "Missing title " + str(rel))
            seen.extend(re.findall(r"^## ([A-L]\d+) ",t,re.M))
            for link in re.findall(r"\]\(([^)]+)\)",t):
                if "://" not in link and not link.startswith("#"):
                    dest = (p.parent/link.split("#")[0]).resolve()
                    check(dest.is_relative_to(ROOT) and dest.is_file(), "Broken link in " + str(rel))
                    count += 1
        check(not re.search(r"(?i)-----BEGIN [A-Z ]*PRIVATE KEY-----|(?:api[_-]?key|password|token)\s*[:=]\s*['\"]?[a-z0-9_/-]{16,}",t), "Possible secret in " + str(rel))
    check(sorted(seen)==sorted(cfg["rules"]), "Missing or duplicated rule")
    print("PASS",len(seen),"rule IDs,",count,"relative links,",len(cfg["required"]),"required files. JSON and basic secret patterns checked.")

def content(cfg, profile, extra):
    names = list(dict.fromkeys(cfg["profiles"]["essential"] + cfg["profiles"][profile] + extra))
    blocks = []
    for n in names:
        check(n in cfg["required"] and n.endswith(".md") and not n.startswith("reports/"),"Only listed shareable Markdown may be selected")
        text = read(n)
        text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)",r"\1 (source \2)",text)
        blocks.append("## Source "+n+" / SHA256 "+digest(read(n))+"\n\n"+text)
    return "# Generated MINIBRAIN "+profile+" "+cfg["version"]+"\n\nOffline selection. Read embedded sources. Request missing required context before acting. Source paths are labels. Review privacy before sharing.\n\n"+"\n".join(blocks)

def main():
    a = argparse.ArgumentParser()
    a.add_argument("action", choices=["validate","setup","init","bundle","sync","check"])
    a.add_argument("path", nargs="?",type=Path)
    a.add_argument("--profile",default="engineering")
    a.add_argument("--include",action="append",default=[])
    a.add_argument("--apply",action="store_true")
    x = a.parse_args()
    cfg = json.loads(read("config/system.json"))
    validate(cfg)
    if x.action in ("validate","setup"):
        if x.action=="setup":
            print("Read", ROOT/"AGENTS.md","first. No settings changed.")
        return
    check(x.path is not None,"Provide a destination")
    p = x.path.resolve()
    check(not p.is_relative_to(ROOT),"Use a separate destination")
    if x.action=="init":
        check(p.is_dir(),"Choose an existing project folder")
        folder = p/".minibrain"
        check(not folder.exists() and not folder.is_symlink(),"Existing records protected")
        print("Create PROJECT, HANDOFF, RECORD and START in",folder)
        if x.apply:
            folder.mkdir()
            for n in ("PROJECT","HANDOFF","RECORD"):
                with (folder/(n+".md")).open("x",encoding="utf8") as f:
                    f.write(read("templates/"+n+".md"))
            with (folder/"START.md").open("x",encoding="utf8") as f:
                f.write("# Project entry\n\nAsk for the current MINIBRAIN location. Read its AGENTS.md, then PROJECT.md and HANDOFF.md here. Compare the repository with the handoff. Follow the approved scope.\n")
        return
    check(p.suffix==".md" and not x.path.is_symlink(),"Use a regular Markdown destination")
    body = content(cfg,x.profile,x.include)
    if x.action=="check":
        old = p.read_text(encoding="utf8").split("\n",1)
        check(len(old)==2 and old[1]==body and old[0].startswith("<!-- Generated UTC "),"Stale or modified bundle")
        print("PASS bundle matches selected sources")
        return
    check(not p.exists(),"Existing file protected. Use a new versioned filename.")
    print("New selection",x.profile,p,digest(body))
    if x.apply:
        with p.open("x",encoding="utf8") as f:
            f.write("<!-- Generated UTC "+datetime.now(timezone.utc).isoformat()+" -->\n"+body)
if __name__=="__main__":
    try:
        main()
    except (OSError,ValueError,KeyError,TypeError) as e:
        sys.exit("STOP "+str(e))
