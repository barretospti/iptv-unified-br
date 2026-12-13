"""Pesquisa toda a lista de interesse de uma vez, sem publicar links não revisados."""
import json
from pathlib import Path
import re
import build

def key(value):
    return re.sub(r"[^a-z0-9]+"," ",build.norm(value)).strip()

def names(target):
    return {key(n) for n in (target["titulo"],target["alternativo"]) if n}

def match(title,aliases):
    # Não confundir Power com Power Rangers nem Dexter com seus derivados.
    text=key(title)
    return any(text==n or re.fullmatch(re.escape(n)+r" (?:19\d\d |20\d\d )?(?:s\d+e\d+|temporada \d+|episodio \d+|\d+x\d+|season \d+|episode \d+|complete series|serie completa|19\d\d|20\d\d|\d+p|hd|sd)(?: .*)?",text) for n in aliases)

def main():
    regular,short=build.curation_targets()
    targets=regular+short
    aliases=[names(t) for t in targets]
    sources={}
    for file in Path("public").glob("*.m3u"):
        if file.stem not in ("playlist","series-vod","canais-series"): continue
        sources[file.name]={line.split(",",1)[-1] for line in file.read_text(encoding="utf8").splitlines() if line.startswith("#EXTINF:")}
    for filename in ("opensubtitles-ptbr.json","legendas.json"):
        sources[filename]={r["titulo"] for r in json.loads((Path("public")/filename).read_text(encoding="utf8")) if r["tipo"]=="series"}
    for source in build.SOURCES:
        path=build.CACHE/(source[0]+".json")
        if path.exists():
            rows=json.loads(path.read_text(encoding="utf8"))
            sources[path.name]={r["title"] for r in rows if r["kind"] in ("live","series") and build.eligible(r)}
    vod=build.CACHE/"nexus-vod-discovery-v1.json"
    if vod.exists():
        sources[vod.name]={r["attrs"].get("series-title") or r["title"] for r in json.loads(vod.read_text(encoding="utf8"))["rows"] if r["kind"]=="series"}
    lookup={}
    for i,group in enumerate(aliases):
        for name in group: lookup.setdefault(name.split()[0],set()).add(i)
    found=set()
    for source,titles in sources.items():
        for title in titles:
            for i in lookup.get(key(title).partition(" ")[0],()):
                if match(title,aliases[i]): found.add((targets[i]["titulo"],source,title))
    print(len(regular),"séries,",len(short),"mininovelas e minisséries,",len(sources),"arquivos,",len(found),"ocorrência(s) para revisão")
    for hit in sorted(found): print(*hit,sep=" | ")

if __name__=="__main__":
    main()
