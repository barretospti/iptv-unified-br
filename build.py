#!/usr/bin/env python3
"""Aggregate public media links; never proxy or download video."""
import concurrent.futures as cf
import datetime as dt
import json
import re
import unicodedata
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit, urljoin

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "public"
CACHE = ROOT / ".source-cache"
EPG = "https://dearbulut.github.io/iptv/epg/guide.xml.gz"
# name, URL, scope, type, upstream checks, project
SOURCES = [
 ("cattv-br","https://raw.githubusercontent.com/SamuelSantos-R/cattv-playlist/main/playlist/br.m3u","br","live",True,"https://github.com/SamuelSantos-R/cattv-playlist"),
 ("nexonic-br","https://nexonic-technologies.github.io/nexonic-iptv/playlists/countries/br.m3u","br","live",True,"https://github.com/nexonic-technologies/nexonic-iptv"),
 ("doubo-br","https://cdn.jsdelivr.net/gh/streamline-iptv/iptv-playlists@dist/countries/br.m3u","br","live",True,"https://github.com/streamline-iptv/iptv-playlists"),
 ("nexus-br","https://dearbulut.github.io/iptv/playlists/country/br.m3u","br","live",False,"https://github.com/dearbulut/iptv"),
 ("iptv-org-br","https://iptv-org.github.io/iptv/countries/br.m3u","br","live",False,"https://github.com/iptv-org/iptv"),
 ("iptv-com-br","https://raw.githubusercontent.com/iptv-com/iptv/main/lists/brazil.m3u","br","live",False,"https://github.com/iptv-com/iptv"),
 ("iptv-org-por","https://iptv-org.github.io/iptv/languages/por.m3u","pt","live",False,"https://github.com/iptv-org/iptv"),
 ("nexonic-por","https://nexonic-technologies.github.io/nexonic-iptv/playlists/languages/pt.m3u","pt","live",True,"https://github.com/nexonic-technologies/nexonic-iptv"),
 ("iptv-org-pt","https://iptv-org.github.io/iptv/countries/pt.m3u","pt","live",False,"https://github.com/iptv-org/iptv"),
 ("public-br","https://raw.githubusercontent.com/bitinfinitus/public-domain-catalog/main/catalog/pt/canais_ao_vivo_-_brasil.m3u8","br","live",False,"https://github.com/bitinfinitus/public-domain-catalog"),
 ("public-pt-catalog","https://raw.githubusercontent.com/bitinfinitus/public-domain-catalog/main/catalog/pt/public_domain_master_pt.m3u8","world","mixed",False,"https://github.com/bitinfinitus/public-domain-catalog"),
 ("nexonic-world","https://nexonic-technologies.github.io/nexonic-iptv/playlists/verified.m3u","world","live",True,"https://github.com/nexonic-technologies/nexonic-iptv"),
 ("doubo-world","https://cdn.jsdelivr.net/gh/streamline-iptv/iptv-playlists@dist/index.m3u","world","live",True,"https://github.com/streamline-iptv/iptv-playlists"),
 ("nexus-online","https://dearbulut.github.io/iptv/playlists/online.m3u","world","live",True,"https://github.com/dearbulut/iptv"),
 ("free-tv","https://raw.githubusercontent.com/Free-TV/IPTV/master/playlist.m3u8","world","live",False,"https://github.com/Free-TV/IPTV"),
 ("iptv-org-world","https://iptv-org.github.io/iptv/index.m3u","world","live",False,"https://github.com/iptv-org/iptv"),
 ("legal-free-movies","https://biskyt.github.io/legalFreeIPTVplaylist/movies.m3u","world","movie",False,"https://github.com/biskyt/legalFreeIPTVplaylist"),
 ("publicdomain-movies","https://raw.githubusercontent.com/onlinem3u/publicdomainm3u/main/movies.m3u","world","movie",False,"https://github.com/OnlineM3U/publicdomainm3u"),
 ("publicdomain-series","https://raw.githubusercontent.com/onlinem3u/publicdomainm3u/main/series.m3u","world","series",False,"https://github.com/OnlineM3U/publicdomainm3u"),
 ("nexonic-movies","https://nexonic-technologies.github.io/nexonic-iptv/playlists/vod/movies.m3u","world","movie",False,"https://github.com/nexonic-technologies/nexonic-iptv"),
 ("nexonic-series","https://nexonic-technologies.github.io/nexonic-iptv/playlists/vod/series.m3u","world","series",False,"https://github.com/nexonic-technologies/nexonic-iptv"),
 ("nexus-movies","https://dearbulut.github.io/iptv/playlists/vod/movies.m3u","world","movie",False,"https://github.com/dearbulut/iptv"),
 ("nexus-series","https://dearbulut.github.io/iptv/playlists/vod/series.m3u","world","series",False,"https://github.com/dearbulut/iptv"),
 ("nexonic-radio-br","https://nexonic-technologies.github.io/nexonic-iptv/playlists/radio/countries/br.m3u","br","radio",False,"https://github.com/nexonic-technologies/nexonic-iptv"),
]
ATTR = re.compile(r'([\w-]+)="([^"]*)"')
PLUTO = re.compile(r'pluto[\s._-]*tv|pluto\.tv|plutotv|pluto\.','i' if False else re.I)
PT = re.compile(r'\b(?:por|pt(?:[-_]br|[-_]pt)?|portugu[eê]s|portuguese|brazilian portuguese)\b',re.I)
PTBR = re.compile(r'\b(?:pt[-_]br|por[-_]br|portugu[eê]s brasileiro|brazilian portuguese)\b',re.I)
CATEGORIES = {
 "sports":"Esportes","esportes":"Esportes","movies":"Filmes","filmes":"Filmes",
 "series":"Séries","news":"Notícias","noticias":"Notícias","kids":"Infantil",
 "infantil":"Infantil","animation":"Animação","documentary":"Documentários",
 "documentarios":"Documentários","music":"Música","musica":"Música",
 "education":"Educação","public":"Públicos","culture":"Cultura",
 "entertainment":"Entretenimento","general":"TV geral","religious":"Religiosos",
 "cooking":"Culinária","science":"Ciência","comedy":"Comédia","business":"Negócios",
 "travel":"Viagens","auto":"Automobilismo","classic":"Clássicos","radio":"Rádios"
}
def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',s.lower()) if not unicodedata.combining(c))

def fetch(url, limit=24*1024*1024):
    req=urllib.request.Request(url, headers={"User-Agent":"IPTV-Unified-BR/1.0 (public link index)"})
    with urllib.request.urlopen(req,timeout=35) as response:
        raw=response.read(limit+1)
    if len(raw)>limit: raise ValueError("source exceeds byte limit")
    return raw.decode("utf-8-sig",errors="replace")

def parse(body, source):
    name,base,scope,kind,checked,_=source
    if not body.lstrip().startswith("#EXTM3U"): raise ValueError("not an M3U")
    if "#EXT-X-TARGETDURATION" in body or "#EXT-X-STREAM-INF" in body:
        raise ValueError("HLS media manifest, not channel list")
    pending=None
    extra=[]
    for raw in body.splitlines():
        line=raw.strip()
        if line.startswith("#EXTINF:"):
            # Split at the first comma outside quoted attributes.
            split=re.search(r',(?=(?:[^"]*"[^"]*")*[^"]*$)',line)
            if not split: continue
            head=line[:split.start()]
            title=line[split.end():].strip()
            pending=(head,title,dict(ATTR.findall(head)))
            extra=[]
        elif pending and line.startswith(("#EXTVLCOPT:","#KODIPROP:","#EXTGRP:")):
            extra.append(line)
        elif pending and line and not line.startswith("#"):
            head,title,a=pending
            pending=None
            url=urljoin(base,line)
            parts=urlsplit(url)
            if parts.scheme not in ("http","https") or not parts.hostname or parts.username or parts.password: continue
            if re.search(r'(?i)(?:[?&](?:username|password|token|auth|key|signature|sig|access_token)=|/(?:live|movie|series)/[^/]+/[^/]+/\d+)',url): continue
            if PLUTO.search(" ".join([url,head,title]+extra)): continue
            if any(re.search(r'(?i)(?:license_key|license_type|drm|authorization|cookie)',x) for x in extra): continue
            if not title: continue
            group=a.get("group-title","TV geral")
            t=a.get("tvg-type","").lower()
            k=kind
            if k=="mixed":
                if t in ("movie","series"): k=t
                elif t in ("episode","show"): k="series"
                elif re.search(r'(?i)s[eé]ries|series',group): k="series"
                elif re.search(r'(?i)filmes|movies|anima[cç][aã]o',group): k="movie"
                else: k="live"
            langs=" ".join(a.get(x,"") for x in ("tvg-language","audio-language","audio-lang","language"))
            subs=" ".join(a.get(x,"") for x in ("subtitle-language","subtitles","subtitle-lang"))
            country=a.get("tvg-country","")
            # Country and language membership are independent; localized titles are not audio evidence.
            br=scope=="br" or bool(re.search(r'(?i)(?:^|[,; ])BR(?:$|[,; ])',country)) or bool(re.search(r'\.br(?:@|$)',a.get("tvg-id",""),re.I))
            pt=scope=="pt" or bool(PT.search(langs)) or (br and k in ("live","radio"))
            dub=bool(re.search(r'(?i)\bdublado\b|\bdublagem\b',title))
            sub=bool(PT.search(subs)) or bool(re.search(r'(?i)legendad[oa]s?\s*(?:em\s*)?(?:pt[- ]?br|portugu[eê]s)',title))
            rank=0 if br else 1 if PTBR.search(langs) or dub else 2 if sub else 3 if pt else 4
            quality=0
            for q,num in (("2160",2160),("4k",2160),("1080",1080),("720",720),("480",480)):
                if re.search(r'(?i)\b'+q+r'p?\b',title+" "+a.get("tvg-name","")+" "+a.get("resolution","")): quality=max(quality,num)
            yield dict(head=head,title=title,attrs=a,extra=extra,url=url,kind=k,br=br,pt=pt,sub=sub,dub=dub,rank=rank,quality=quality,checked=checked,source=name,group=group)

def load(source):
    name=source[0]
    cache=CACHE/(name+".json")
    try:
        rows=list(parse(fetch(source[1]),source))
        if not rows: raise ValueError("empty usable source")
        CACHE.mkdir(exist_ok=True)
        cache.write_text(json.dumps(rows,ensure_ascii=False),encoding="utf8")
        return rows,{"source":name,"state":"fresh","entries":len(rows)}
    except Exception as err:
        if cache.exists():
            rows=json.loads(cache.read_text(encoding="utf8"))
            return rows,{"source":name,"state":"cached","entries":len(rows),"error":str(err)[:200]}
        return [],{"source":name,"state":"failed","entries":0,"error":str(err)[:200]}

def identity(row):
    i=row["attrs"].get("tvg-id","").strip().lower()
    # Don't collapse episodes or different channel editions by name.
    if i and i not in ("null","none","-"): return (row["kind"],i)
    return (row["kind"],row["url"])

def merge(rows):
    by_url={}
    for r in rows:
        key=(r["kind"],r["url"])
        score=lambda a:(a["rank"],not a["checked"],-a["quality"])
        if key not in by_url: by_url[key]=r
        else:
            old=by_url[key]
            best=min((old,r),key=score).copy()
            for attr in ("br","pt","sub","dub","checked"): best[attr]=old[attr] or r[attr]
            best["rank"]=min(old["rank"],r["rank"])
            best["quality"]=max(old["quality"],r["quality"])
            by_url[key]=best
    result={}
    for r in by_url.values():
        key=identity(r)
        if key not in result or (r["rank"],not r["checked"],-r["quality"]) < (result[key]["rank"],not result[key]["checked"],-result[key]["quality"]):
            result[key]=r
    return sorted(result.values(),key=lambda r:(r["rank"],r["kind"]!="live",norm(r["group"]),norm(r["title"])))

def category(r):
    g=r["group"].split(";")[0].strip()
    return CATEGORIES.get(norm(g),g or "TV geral")
def group(r):
    prefix="Brasil" if r["br"] else "Português" if r["pt"] or r["dub"] else "Legendado PT" if r["sub"] else "Internacional"
    if r["kind"]=="movie": return "Filmes | "+prefix
    if r["kind"]=="series": return "Séries | "+prefix
    if r["kind"]=="radio": return "Rádios | "+prefix
    return prefix+" | "+category(r)

def write_list(path, rows):
    lines=['#EXTM3U x-tvg-url="'+EPG+'"']
    for r in rows:
        head=re.sub(r'\s+group-title="[^"]*"','',r["head"])
        head+=' group-title="'+group(r).replace('"',"'")+'"'
        if r["kind"] in ("movie","series") and not r["attrs"].get("tvg-type"):
            head+=' tvg-type="'+r["kind"]+'"'
        lines.append(head+","+r["title"])
        lines.extend(r["extra"])
        lines.append(r["url"])
    temp=path.with_suffix(".tmp")
    temp.write_text("\n".join(lines)+"\n",encoding="utf8")
    temp.replace(path)

def main():
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        loaded=list(pool.map(load,SOURCES))
    rows=merge([r for batch,_ in loaded for r in batch])
    if not any(r["br"] and r["kind"]=="live" for r in rows):
        raise SystemExit("No Brazilian live channels: preserving previous published playlists")
    OUT.mkdir(exist_ok=True)
    filters={
      "playlist":lambda r:True,
      "brasil":lambda r:r["br"] and r["kind"]=="live",
      "portugues":lambda r:r["br"] or r["pt"] or r["dub"] or r["sub"],
      "esportes":lambda r:r["kind"]=="live" and norm(category(r))=="esportes",
      "filmes":lambda r:r["kind"]=="movie",
      "series":lambda r:r["kind"]=="series",
      "infantil":lambda r:r["kind"]=="live" and norm(category(r)) in ("infantil","animacao"),
      "internacional":lambda r:not (r["br"] or r["pt"] or r["dub"] or r["sub"]),
      "radios":lambda r:r["kind"]=="radio",
    }
    counts={}
    for name,test in filters.items():
        selected=[r for r in rows if test(r)]
        write_list(OUT/(name+".m3u"),selected)
        counts[name]=len(selected)
    report={"updated_utc":dt.datetime.now(dt.timezone.utc).isoformat(),
      "counts":counts,"sources":[status for _,status in loaded],
      "upstream_checked_entries":sum(r["checked"] for r in rows),
      "note":"Upstream checks are not a guarantee of playback in Brazil; no independent per-stream probe yet.",
      "epg":EPG}
    (OUT/"status.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
