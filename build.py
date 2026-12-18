#!/usr/bin/env python3
"""Aggregate public media links; never proxy or download video."""
import concurrent.futures as cf
import datetime as dt
from email.utils import parsedate_to_datetime
import json
import hashlib
import gzip
import subprocess
import shutil
import os
import re
import unicodedata
import urllib.request
import urllib.error
import time
from pathlib import Path
from urllib.parse import urlsplit, urljoin, quote, unquote, urlencode

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "public"
CACHE = ROOT / ".source-cache"
EPG = "https://dearbulut.github.io/iptv/epg/guide.xml.gz"
EPG_BR = "https://raw.githubusercontent.com/iptv-com/epg/main/guides/brazil.xml"
# name, URL, scope, type, upstream checks, project
SOURCES = [
 ("runtime-br","https://raw.githubusercontent.com/josemtocco/m3u-fast-br/main/playlists/runtime-tv.m3u","br","live",False,"https://github.com/josemtocco/m3u-fast-br"),
 ("pluto-br","https://raw.githubusercontent.com/BuddyChewChew/app-m3u-generator/main/playlists/plutotv_br.m3u","br","live",False,"https://github.com/BuddyChewChew/app-m3u-generator"),
 ("m3upt","https://m3upt.com/iptv","world","live",False,"https://github.com/LITUATUI/M3UPT"),
 ("freecasthub","https://raw.githubusercontent.com/freecasthub/public-iptv/main/playlist.m3u","world","live",False,"https://github.com/freecasthub/public-iptv"),
 ("public-classic-series","https://raw.githubusercontent.com/bitinfinitus/public-domain-catalog/main/catalog/pt/series_classicas_de_tv_dominio_publico.m3u8","world","series",False,"https://github.com/bitinfinitus/public-domain-catalog"),
 ("doubo-lutas","https://doubo.tv/m3u/topics/combat-sports.m3u","world","live",False,"https://doubo.tv/en/combat-sports/"),
 ("doubo-futebol","https://doubo.tv/m3u/topics/football.m3u","world","live",False,"https://doubo.tv/en/football/"),
 ("doubo-cinema","https://doubo.tv/m3u/topics/movies.m3u","world","live",False,"https://doubo.tv/en/movies/"),
 ("doubo-esportes","https://cdn.jsdelivr.net/gh/streamline-iptv/iptv-playlists@dist/categories/sports.m3u","world","live",False,"https://doubo.tv/en/lists/doubo-sports/"),
 ("doubo-motor","https://doubo.tv/m3u/topics/motorsport.m3u","world","live",False,"https://doubo.tv/en/motorsport/"),
 ("doubo-documentarios","https://doubo.tv/m3u/topics/documentaries.m3u","world","live",False,"https://doubo.tv/en/documentaries/"),
 ("legal-free-live","https://biskyt.github.io/legalFreeIPTVplaylist/live.m3u","world","live",False,"https://github.com/biskyt/legalFreeIPTVplaylist"),
 ("coldopen","https://iptv.coldopen.dev/channels.m3u","world","live",False,"https://github.com/searlsco/iptv"),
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
 ("nexonic-radio-br","https://nexonic-technologies.github.io/nexonic-iptv/playlists/radio/countries/br.m3u","br","radio",False,"https://github.com/nexonic-technologies/nexonic-iptv"),
]
ATTR = re.compile(r'([\w-]+)="([^"]*)"')
PLUTO = re.compile(r'pluto[\s._-]*tv|pluto\.tv|plutotv|pluto\.|(?:jmp2\.uk|i\.mjh\.nz)/plu[-/]|(?:^|[/.])plu-[a-z0-9]+',re.I)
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


# Targets are monitored by name; matching a name never authorizes a paid feed.
TARGETS = {
 "Futebol": {
   "CazéTV":r"caze\s*tv", "GE TV":r"\bge\s*(?:tv|fast)\b",
   "Canal GOAT":r"\b(?:canal\s*)?goat\b", "SportyNet":r"sporty\s*net",
   "XSports":r"x\s*sports", "FIFA+":r"fifa\s*(?:\+|plus)",
   "CBS Sports Golazo":r"cbs.*golazo", "Canal do Inter":r"canal do inter|inter tv",
   "N Sports":r"\bn\s*sports\b", "Red Bull TV":r"red\s*bull\s*tv",
   "TNT Sports (eventos)":r"tnt\s*sports.*(?:free|gratis|evento)",
   "ESPN (eventos)":r"espn.*(?:free|gratis|evento)"
 },
 "Lutas": {
   "SFT Combat":r"sft\s*combat","UFC (gratuito)":r"\bufc\b",
   "PFL MMA":r"\bpfl\b","Bellator MMA":r"bellator",
   "Combate Global":r"combate\s*global","Fight Network":r"fight\s*network",
   "FightBox":r"fight\s*box","FITE 24/7":r"fite\s*24",
   "GLORY Kickboxing":r"glory.*kickboxing|^glory$",
   "DAZN Combat":r"dazn\s*combat","Swerve Combat":r"swerve\s*combat",
   "TNA Wrestling":r"tna.*wrestling","Combate (eventos)":r"combate.*(?:free|gratis|evento)"
 },
 "Cinema": {
   "Adrenalina Freezone":r"adrenalina\s*free\s*zone","Filmelier TV":r"filmelier",
   "Sony One Cinema":r"sony\s*one\s*cinema","NetMovies":r"net\s*movies",
   "Runtime Ação":r"runtime.*acao","Runtime Comédia":r"runtime.*comedia",
   "Cine Pipoca":r"cine\s*pipoca","MovieSphere":r"movie\s*sphere",
   "MyTime Movie Network":r"my\s*time.*movie","Sato Company":r"sato",
   "Cine Brasil TV":r"cine\s*brasil","Classique TV":r"classique",
   "CINDIE TV":r"cindie"
 }
}
# The full subscription channels are not eligible just because a URL is public.
PAID = re.compile(r"^(?:combate|premiere(?:\s*\d+)?|sportv(?:\s*\d+)?|espn(?:\s*\d+)?|hbo(?:\s*(?:2|plus|family|signature|mundi|xtreme|pop))?|telecine(?:\s*(?:action|premium|touch|fun|pipoca|cult))?|megapix|warner\s*channel|universal\s*tv|discovery\s*channel|national\s*geographic|tnt\s*sports)(?:\s*(?:hd|fhd|sd|4k|1080p|720p))*$",re.I)
def clean_title(t):
    return re.sub(r"\s*\([^)]*\)\s*|\s*\[[^]]*\]\s*"," ",norm(t)).strip()
def target_matches(r):
    if r["kind"]!="live": return []
    t=norm(r["title"]+" "+r["attrs"].get("tvg-name",""))
    return [(g,n) for g,items in TARGETS.items() for n,rx in items.items() if re.search(rx,t,re.I)]
def retry_deadline(value, now):
    """Parse Retry-After as a delay or HTTP date, with a fallback for missing headers."""
    value=(value or "").strip()
    try:
        if value.isascii() and value.isdecimal():
            return now+int(value)
        date=parsedate_to_datetime(value)
        if date.tzinfo is None:
            date=date.replace(tzinfo=dt.timezone.utc)
        return max(now,date.timestamp())
    except (TypeError,ValueError,OverflowError,OSError):
        return now+600

def commons_pause():
    try:
        return max(0,float((CACHE/"commons-retry-until").read_text())-time.time())
    except (OSError,ValueError):
        return 0

def probe(r):
    # Read a small manifest or media prefix only. Never download full video.
    try:
        req=urllib.request.Request(r["url"],headers={"User-Agent":"IPTV-Unified-BR/1.0","Range":"bytes=0-8191"})
        with urllib.request.urlopen(req,timeout=9) as resp:
            mime=resp.headers.get("Content-Type","").lower()
            buf=resp.read(8192)
            if buf.lstrip().startswith(b"#EXTM3U") and (b"#EXT-X-" in buf or b"#EXTINF:" in buf):
                return "manifesto_hls"
            if buf and (mime.startswith(("video/","audio/")) or (len(buf)>188 and buf[0]==0x47 and buf[188]==0x47)):
                return "resposta_midia"
            return "resposta_nao_confirmada"
    except urllib.error.HTTPError as exc:
        if exc.code==429 and r.get("source","").startswith("commons-"):
            deadline=retry_deadline(exc.headers.get("Retry-After") if exc.headers else None,time.time())
            CACHE.mkdir(exist_ok=True)
            (CACHE/"commons-retry-until").write_text(str(deadline))
            return "limite_http_429"
        return "indisponivel_no_servidor: "+str(exc)[:120]
    except Exception as exc:
        return "indisponivel_no_servidor: "+str(exc)[:120]
def target_report(rows):
    matches={}
    for r in rows:
        for g,n in target_matches(r): matches.setdefault((g,n),[]).append(r)
    candidates=[]
    for items in matches.values(): candidates.extend(items[:3])
    unique={r["url"]:r for r in candidates}
    with cf.ThreadPoolExecutor(max_workers=12) as pool:
        checks=dict(zip(unique,pool.map(probe,unique.values())))
    report=[]
    for g,items in TARGETS.items():
        for n in items:
            hits=matches.get((g,n),[])
            report.append({"categoria":g,"canal":n,"encontrados":len(hits),
              "resultados":[{"titulo":r["title"],"fonte":r["source"],"checagem":checks.get(r["url"],"nao_testado")} for r in hits[:3]]})
    return report,checks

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
            if PLUTO.search(" ".join([url,head,title]+extra)) and name!="pluto-br": continue
            if any(re.search(r'(?i)(?:license_key|license_type|drm|authorization|cookie)',x) for x in extra): continue
            if not title or PAID.fullmatch(clean_title(title)): continue
            if paid_live_name(title, a.get("tvg-id","")) and name!="pluto-br": continue
            if parts.hostname in ("cdn-1.netplaygo.com.br","170.83.16.50","bob.x1co.com.br","bob.x1colegal.com","x1colegal.com","stream.ichibantv.com"): continue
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
            sub=bool(PTBR.search(subs)) or bool(re.search(r'(?i)legendad[oa]s?\s*(?:em\s*)?(?:pt[- ]?br|portugu[eê]s brasileiro)',title))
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


# Explicitly block common subscription-only linear brands; free branded editions
# need review instead of being inferred from a working URL.
def paid_live_name(title, tvgid):
    t=norm(title+" "+tvgid)
    return bool(re.search(r"\b(?:cartoon\s*network|tooncast|nickonline|nickelodeon|discovery\s*(?:channel|kids|turbo|science|theater|world)|national\s*geographic|history\s*(?:channel|2)?|animal\s*planet|spor\s*tv|premiere|telecine|megapix|hbo|espn|warner\s*channel|universal\s*tv)\b",t,re.I)) and not bool(re.search(r"\b(?:fast|free|eventos|youtube)\b",t,re.I))

def eligible(r):
    # Also reapply new policy to cached entries produced by older versions.
    if PLUTO.search(" ".join([r["url"],r["head"],r["title"]]+r["extra"])) and r["source"]!="pluto-br": return False
    if PAID.fullmatch(clean_title(r["title"])) or (r["source"]!="pluto-br" and paid_live_name(r["title"],r["attrs"].get("tvg-id",""))): return False
    if urlsplit(r["url"]).hostname in ("cdn-1.netplaygo.com.br","170.83.16.50","bob.x1co.com.br","bob.x1colegal.com","x1colegal.com","stream.ichibantv.com"): return False
    return True

def label_key(r):
    name=r["attrs"].get("tvg-name","").strip()
    t=norm(r["title"] if not name or name.isdigit() else name)
    t=re.sub(r"\b(?:2160p|1080p|720p|576p|480p|4k|uhd|fhd|hd|sd)\b"," ",t)
    t=re.sub(r"\[(?:not 24/7|geo-blocked)\]"," ",t)
    t=re.sub(r"[^a-z0-9]+"," ",t).strip()
    return t

def live_identity(r):
    i=r["attrs"].get("tvg-id","").strip().lower()
    # Strip technical quality variants, not regional feeds.
    i=re.sub(r"@(?:hd|sd|fhd|uhd|4k|1080p|720p|480p)$","",i)
    country=r["attrs"].get("tvg-country","").lower()
    if not country:
        match=re.search(r"\.([a-z]{2})(?:@|$)",i)
        country=match.group(1) if match else ("br" if r["br"] else "")
    edition=i.split("@",1)[1] if "@" in i else ""
    # Names with distinct region editions remain distinct.
    return (r["kind"],label_key(r),country,edition)

def media_evidence(r):
    # A Portuguese catalog title alone does not identify its audio.
    a=r["attrs"]
    audio=" ".join(a.get(k,"") for k in ("audio-language","audio-lang","tvg-language","language"))
    subs=" ".join(a.get(k,"") for k in ("subtitle-language","subtitle-lang","subtitles"))
    dub=bool(re.search(r"\bdublad[oa]s?\b|\bdublagem\b",norm(r["title"])))
    sub=bool(PTBR.search(subs)) or bool(re.search(r"\blegendad[oa]s?\s*(?:em\s*)?(?:pt[-_ ]?br|portugues brasileiro)\b",norm(r["title"])))
    native_brazilian = r["source"]=="public-pt-catalog" and "patrimonio do cinema brasileiro" in norm(r["group"])
    return bool(PT.search(audio)) or dub or native_brazilian, sub

def language_probe(r):
    # Bounded metadata inspection, only for curated VOD sources.
    if not shutil.which("ffprobe"): return {"state":"ffprobe_ausente"}
    try:
        cmd=["ffprobe","-v","error","-rw_timeout","5000000","-probesize","1500000","-analyzeduration","3000000","-protocol_whitelist","http,https,tcp,tls,crypto","-show_entries","stream=codec_type:stream_tags=language","-of","json",r["url"]]
        p=subprocess.run(cmd,capture_output=True,text=True,timeout=12)
        if p.returncode: return {"state":"nao_confirmado"}
        streams=json.loads(p.stdout).get("streams",[])
        audio=[x.get("tags",{}).get("language","") for x in streams if x.get("codec_type")=="audio"]
        subs=[x.get("tags",{}).get("language","") for x in streams if x.get("codec_type")=="subtitle"]
        return {"state":"faixas_lidas" if streams else "nao_confirmado","audio":audio,"legendas":subs}
    except Exception: return {"state":"nao_confirmado"}

def commons_queue(rows,last_check,previous):
    # Give new shows a turn before revisiting other episodes, even across runs.
    ordered=sorted(rows,key=lambda r:(last_check(r),not r.get("external_subtitle"),
        r["kind"]!="series",editorial_rank(os_query(r)),r["title"]))
    seen=set(previous)
    first,rest=[],[]
    for r in ordered:
        title=vod_title_key(r) or r["url"]
        (rest if title in seen else first).append(r)
        seen.add(title)
    return first+rest

def quality_audit(rows):
    CACHE.mkdir(exist_ok=True)
    path=CACHE/"quality-v2.json"
    try: cache=json.loads(path.read_text(encoding="utf8"))
    except Exception: cache={}
    now=dt.datetime.now(dt.timezone.utc).timestamp()
    def key(r): return hashlib.sha256(r["url"].encode()).hexdigest()
    def fresh(r):
        d=cache.get(key(r),{})
        if d.get("response")=="limite_http_429":
            return False
        valid=d.get("response") in ("manifesto_hls","resposta_midia")
        days=1 if r["kind"]=="live" else 14
        return now-d.get("time",0)<(days*86400 if valid else 5*3600)
    live=[r for r in rows if r["kind"]=="live" and brazilian_live(r)]
    vod=sorted((r for r in rows if r["kind"] in ("movie","series")),key=lambda r:(not any(media_evidence(r)),r["rank"],norm(r["title"])))
    live=list({r["url"]:r for r in live}.values())
    vod=list({r["url"]:r for r in vod}.values())
    candidates=sorted((r for r in live if not fresh(r)),key=lambda r:cache.get(key(r),{}).get("time",0))[:420]
    def priority(r):
        return (not (r.get("subtitle_candidate") or r.get("external_subtitle") or any(media_evidence(r))),
                cache.get(key(r),{}).get("time",0), editorial_rank(os_query(r)))
    paused=commons_pause()>0
    candidates += sorted((r for r in vod if not fresh(r)
                          and not (paused and r["source"].startswith("commons-"))),key=priority)[:100]
    def inspect(r):
        status=probe(r)
        old=cache.get(key(r),{})
        ok=status in ("manifesto_hls","resposta_midia")
        data={"time":now,"response":status,"failures":0 if ok else old.get("failures",0)+1,"first_failure":0 if ok else old.get("first_failure") or now}
        if ok and r["kind"] in ("movie","series"):
            data.update(language_probe(r))
        return key(r),data
    # Serialize Commons requests. Stop immediately on rate limiting and rotate
    # untested files ahead of retries on the next scheduled run.
    commons=[r for r in candidates if r["source"].startswith("commons-")]
    candidates=[r for r in candidates if not r["source"].startswith("commons-")]
    with cf.ThreadPoolExecutor(max_workers=16) as pool:
        cache.update(pool.map(inspect,candidates))
    previous={vod_title_key(r) for r in vod if r.get("commons_file") and key(r) in cache}
    for r in commons_queue(commons,lambda r:cache.get(key(r),{}).get("time",0),previous)[:30]:
        status=probe(r)
        candidates.append(r)
        cache[key(r)]={"time":now,"response":status}
        if "429" in status: break
        time.sleep(3)
    active={key(r) for r in rows}
    cache={k:v for k,v in cache.items() if k in active}
    path.write_text(json.dumps(cache,ensure_ascii=False),encoding="utf8")
    report={"testados_nesta_execucao":len(candidates),"testados_cache":len(cache),
            "commons_pausa_segundos":round(commons_pause()),
            "responderam":0,"vod_audio_pt_confirmado":0,"vod_legenda_pt_confirmada":0}
    for r in rows:
        d=cache.get(key(r),{})
        r["responded"]=d.get("response") in ("manifesto_hls","resposta_midia")
        r["checked_response"]=bool(d)
        r["persistent_failure"]=d.get("failures",0)>=3 and now-d.get("first_failure",now)>=2*86400 and not re.search(r"403|451|geo|restricted",d.get("response",""),re.I)
        r["audio_pt_confirmado"]=any(PT.fullmatch(x or "") for x in d.get("audio",[]))
        r["legenda_pt_confirmada"]=any(PTBR.fullmatch(x or "") for x in d.get("legendas",[]))
        a,b=media_evidence(r)
        if r["kind"] in ("movie","series"):
            r["pt"]=a or r["audio_pt_confirmado"]
            r["sub"]=b or r["legenda_pt_confirmada"] or bool(r.get("external_subtitle"))
            r["rank"]=1 if r["pt"] else 2 if r["sub"] else 4
        report["responderam"]+=int(r["responded"])
        report["vod_audio_pt_confirmado"]+=int(r["kind"] in ("movie","series") and r["audio_pt_confirmado"])
        report["vod_legenda_pt_confirmada"]+=int(r["kind"] in ("movie","series") and r["legenda_pt_confirmada"])
    # Count distinct addresses, rather than repeated copies from multiple sources.
    report["responderam"]=len({r["url"] for r in rows if r["responded"]})
    report["vod_audio_pt_confirmado"]=len({r["url"] for r in rows if r["kind"] in ("movie","series") and r["audio_pt_confirmado"]})
    report["vod_legenda_pt_confirmada"]=len({r["url"] for r in rows if r["kind"] in ("movie","series") and r["legenda_pt_confirmada"]})
    return report

def identity(row):
    i=row["attrs"].get("tvg-id","").strip().lower()
    if row["kind"] in ("live","radio") and i and i not in ("null","none","-"):
        return (row["kind"],re.sub(r"@(?:hd|sd|fhd|uhd|4k|1080p|720p|480p)$","",i))
    if row["kind"] in ("movie","series"):
        # Do not collapse a whole series by a shared show identifier.
        if i and i not in ("null","none","-"): return (row["kind"],i,norm(row["title"]))
    return (row["kind"],row["url"])

def merge(rows):
    by_url={}
    score=response_score
    for r in rows:
        key=(r["kind"],r["url"])
        score=response_score
        if key not in by_url: by_url[key]=r
        else:
            old=by_url[key]
            best=min((old,r),key=score).copy()
            for attr in ("br","pt","sub","dub","checked"): best[attr]=old[attr] or r[attr]
            best["rank"]=min(old["rank"],r["rank"])
            best["quality"]=max(old["quality"],r["quality"])
            if not best["attrs"].get("tvg-logo"):
                logo=old["attrs"].get("tvg-logo") or r["attrs"].get("tvg-logo")
                if logo:
                    best["attrs"]=dict(best["attrs"],**{"tvg-logo":logo})
                    best["head"]=re.sub(r'\s+tvg-logo="[^"]*"','',best["head"])+' tvg-logo="'+safe_attr(logo)+'"'
            by_url[key]=best
    result={}
    for r in by_url.values():
        key=identity(r)
        if key not in result or response_score(r) < response_score(result[key]):
            result[key]=r
    final={}
    for r in result.values():
        k=live_identity(r) if r["kind"] in ("live","radio") else identity(r)
        if k not in final or score(r)<score(final[k]): final[k]=r
    return sorted(final.values(),key=lambda r:(r["rank"],r["kind"]!="live",norm(r["group"]),norm(r["title"])))

def category(r):
    tags=target_matches(r)
    if any(t[0]=="Lutas" for t in tags): return "Esportes - Lutas"
    if any(t[0]=="Futebol" for t in tags): return "Esportes - Futebol"
    if any(t[0]=="Cinema" for t in tags): return "Cinema ao vivo"
    if r["source"]=="doubo-lutas": return "Esportes - Lutas"
    if r["source"]=="doubo-futebol": return "Esportes - Futebol"
    if r["source"]=="doubo-cinema": return "Cinema ao vivo"
    if r["source"]=="doubo-motor": return "Esportes - Automobilismo"
    g=r["group"].split(";")[0].strip()
    return CATEGORIES.get(norm(g),g or "TV geral")

def brazilian_live(r):
    if r["kind"] not in ("live","radio"): return False
    if r["source"]=="runtime-br":
        return runtime_br_group(r) is not None
    if r["source"]=="pluto-br":
        # Region-specific FAST catalog; exclude explicitly foreign-language feeds.
        text=norm(r["title"]+" "+r["group"]+" "+r["attrs"].get("tvg-language",""))
        return not bool(re.search(r"\b(?:cbs news|bbc news|euronews|english|ingles|espanol|espanhol|portugal|francais|deutsch|radio|tiktok radio)\b",text))
    a=r["attrs"]
    country=a.get("tvg-country","").strip().lower()
    i=a.get("tvg-id","").lower()
    # An explicit Brazilian edition takes precedence over the network's origin.
    if re.search(r"@(?:br|brazil|brasil)(?:@|$)",i): return True
    if country:
        return bool(re.search(r"(?:^|[,; ])(?:br|brazil|brasil)(?:$|[,; ])",country))
    m=re.search(r"\.([a-z]{2})(?:@|$)",i)
    if m: return m.group(1)=="br"
    if re.search(r"@(?:pt|portugal)(?:@|$)",i): return False
    return bool(r["br"])

def selected_for_brazil(r):
    if r["kind"] in ("movie","series"):
        return bool(r["pt"] or r["sub"])
    return r["kind"]=="live" and brazilian_live(r)

def runtime_br_group(r):
    # Explicit Brazilian channel IDs from the public Runtime FAST catalogue.
    # Exclude Spanish and English variants, including the identically named
    # foreign Runtime and Runtime Familia channels.
    groups={"12972":"Séries","4676":"Filmes","6803":"Filmes","6807":"Filmes",
            "12049":"Filmes","11808":"Infantil","4678":"Filmes","6801":"Filmes",
            "6805":"Filmes","6582":"Séries","11709":"TV ao vivo","2968":"Filmes"}
    return groups.get(r["attrs"].get("tvg-id",""))

def base_group(r):
    if r["kind"]=="movie": return "Filmes"
    if r["kind"]=="series": return "Séries"
    if r["kind"]=="radio": return "Rádios"
    c=norm(category(r))
    if r["source"]=="runtime-br" and runtime_br_group(r): return runtime_br_group(r)
    if r["source"]=="pluto-br":
        g=norm(r["group"])
        t=norm(r["title"])
        if g in ("esportes","sports") or c.startswith("esportes"): return "Esportes"
        if g in ("filmes","movies") or c in ("cinema ao vivo","filmes"): return "Filmes"
        if g in ("infantil","kids","anime","anime & geek","animacao") or re.search(r"\b(?:bob esponja|patrulha canina|nick jr|baby shark|dora|smurfs|padrinhos magicos|nickelodeon toons)\b",t): return "Infantil"
        if g in ("series","nickelodeon","retro","comedia","novelas","jornada nas estrelas","star trek","investigacao","misterios e sobrenatural"): return "Séries"
    if c=="series": return "Séries"
    if c.startswith("esportes"): return "Esportes"
    if c in ("infantil","animacao","kids","children"): return "Infantil"
    if c in ("cinema ao vivo","filmes"): return "Filmes"
    return "TV ao vivo"

MAIN_GROUPS=("TV ao vivo","Esportes","Canais de filmes","Canais de séries","Infantil","Filmes","Séries")

def simple_group(r):
    g=base_group(r)
    if r["kind"]=="live":
        if g=="Filmes": return "Canais de filmes"
        if g=="Séries": return "Canais de séries"
    return g

def group(r):
    return simple_group(r)

def movie_card(title, folder):
    """Keep the title readable even in players with a poster-only grid."""
    from PIL import Image, ImageDraw, ImageFont
    digest=hashlib.sha256(title.encode("utf8")).hexdigest()
    path=folder/(digest[:20]+".png")
    folder.mkdir(parents=True,exist_ok=True)
    colors=["#133947","#342858","#502335","#173d36","#20345b"]
    image=Image.new("RGB",(480,600),colors[int(digest[:2],16)%len(colors)])
    draw=ImageDraw.Draw(image)
    def font(size):
        for face in ("DejaVuSans-Bold.ttf","arialbd.ttf"):
            try: return ImageFont.truetype(face,size)
            except OSError: pass
        return ImageFont.load_default(size=size)
    match=re.fullmatch(r"(.+?)\s*\((\d{4})\)",title)
    name,year=match.groups() if match else (title,"")
    for size in range(80,9,-2):
        face=font(size)
        lines=[]
        for word in name.split():
            if lines and draw.textlength(lines[-1]+" "+word,font=face)<=424:
                lines[-1]+=" "+word
            else:
                lines.append(word)
        text="\n".join(lines)
        x,y,right,bottom=draw.multiline_textbbox((0,0),text,font=face,align="center")
        if right-x<=424 and bottom-y<=360: break
    draw.multiline_text((240-(right+x)/2,290-(bottom+y)/2),text,font=face,fill="white",align="center")
    draw.rounded_rectangle((194,65,286,73),4,fill="#ffca76")
    if year: draw.text((240,524),year,font=font(42),anchor="mm",fill="#ffca76")
    image.save(path)
    return "https://raw.githubusercontent.com/barretospti/iptv-unified-br/main/public/capas/"+path.name


def write_list(path, rows):
    lines=['#EXTM3U x-tvg-url="'+EPG+'"']
    for r in rows:
        head=re.sub(r'\s+group-title="[^"]*"','',r["head"])
        head+=' group-title="'+group(r).replace('"',"'")+'"'
        if r["kind"] in ("movie","series") and not r["attrs"].get("tvg-type"):
            head+=' tvg-type="'+r["kind"]+'"'
        title=r["title"]
        if r["kind"]=="movie":
            head=re.sub(r'\s+tvg-name="[^"]*"','',head,flags=re.I)
            duration,_,attrs=head.partition(" ")
            head=f'{duration} tvg-name="{safe_attr(title)}"'
            if r.get("movie_card"):
                attrs=re.sub(r'\s*tvg-logo="[^"]*"','',attrs,flags=re.I)
                head+=f' tvg-logo="{r["movie_card"]}"'
            head+=" "+attrs
        if r.get("external_subtitle") and not r["pt"]:
            if r.get("descriptive_ptbr"):
                title+=" [Legenda descritiva PT-BR]"
            elif r.get("automatic_ptbr"):
                title+=" [Legenda automática PT-BR]"
            else:
                title+=" [Legenda externa PT-BR]" if r["external_subtitle"]["language"]=="pt-br" else " [Legenda externa PT]"
        lines.append(head+","+title)
        lines.extend(r["extra"])
        lines.append(r["url"])
    temp=path.with_suffix(".tmp")
    temp.write_text("\n".join(lines)+"\n",encoding="utf8")
    temp.replace(path)


# Individually reviewed Brazilian works; attribution and licence retained.
COMMONS_WORKS = [
 ("Fantasma por Acaso (1946)", "Fantasma_Por_Acaso_(Filme_Completo).webm", "movie", "Moacyr Fenelon / Observatório da Cultura", "Public domain (Brazil)"),
 ("Os Bandeirantes (1940)", "Os_Bandeirantes_(1940)_-_FILME_COMPLETO.webm", "movie", "Humberto Mauro / Historia do Cinema Brasileiro", "https://creativecommons.org/licenses/by/3.0/"),
 ("Brasilianas (1945–1964) - coletânea", "AS_Brasilianas_de_Humberto_Mauro,_1945_-1964.webm", "movie", "Humberto Mauro / INCE", "Public domain (Brazil)"),
 ("Lisetta", "Lisetta_(Luiz_Paulino_dos_Santos,_Alcântara_Machado).webm", "movie", "Luiz Paulino dos Santos / Cinemateca Brasileira", "Public domain (Brazil)"),
 ("Quilombo Gurupá na sombra do arrozal (2020)", "Quilombo_Gurupá_na_sombra_do_arrozal.webm", "movie", "Amazônia Real", "https://creativecommons.org/licenses/by/3.0/"),
 ("O Quilombo é o Meu Lugar (2018)", "O_Quilombo_é_o_Meu_Lugar_-_os_impactos_da_mineração_em_Oriximiná.webm", "movie", "Amazônia Real", "https://creativecommons.org/licenses/by/3.0/"),
 ("Brasilianas: O Pinhal", "O_Pinhal.webm", "series", "Humberto Mauro / INCE", "Public domain (Brazil)"),
]
def safe_attr(v):
    return str(v or "").replace('"',"'").replace("\n"," ").replace("\r"," ")
def commons_rows():
    rows=[]
    for title,file,kind,author,lic in COMMONS_WORKS:
        page="https://commons.wikimedia.org/wiki/File:"+quote(file,safe="")
        url="https://commons.wikimedia.org/wiki/Special:FilePath/"+quote(file,safe="")
        src=("commons-br",page,"br",kind,False,page)
        body='#EXTM3U\n#EXTINF:-1 audio-language="pt-BR" tvg-country="BR" group-title="Filmes" source-url="'+safe_attr(page)+'" author="'+safe_attr(author)+'" license="'+safe_attr(lic)+'",'+title+'\n'+url+'\n'
        rows.extend(parse(body,src))
    return rows

def license_ok(v):
    if not isinstance(v,dict): return False
    u=urlsplit(v.get("url",""))
    return u.scheme=="https" and u.hostname=="creativecommons.org" and bool(re.match(r"^/(?:publicdomain/(?:mark|zero)/|licenses/(?:by|by-sa|by-nc|by-nc-sa|by-nd|by-nc-nd)/)",u.path))
def archive_media(u):
    p=urlsplit(u or "")
    return p.scheme=="https" and p.hostname=="archive.org" and p.path.startswith("/download/") and bool(re.search(r"\.(?:mp4|webm|m4v|ogv)$",p.path,re.I)) and not p.query
def nexus_vod_rows(data):
    rows=[]
    def append(item,kind,parent=None):
        parent=parent or {}
        lic=item.get("license") or parent.get("license")
        url=item.get("url","")
        if not license_ok(lic) or not archive_media(url): return
        title=safe_attr(item.get("title"))
        if not title: return
        if kind=="series":
            title=safe_attr(parent.get("title"))+" - "+(f"S{item['season']:02d}E{item['episode']:02d} " if isinstance(item.get("season"),int) and isinstance(item.get("episode"),int) else f"Episódio {item['episode']} - " if isinstance(item.get("episode"),int) else "")+title
        else:
            if isinstance(item.get("year"),int): title+=f" ({item['year']})"
        langs=item.get("languages",item.get("language",""))
        if isinstance(langs,list): langs=" ".join(x for x in langs if isinstance(x,str))
        subs=item.get("subtitle_languages","")
        if isinstance(subs,list): subs=" ".join(x for x in subs if isinstance(x,str))
        poster=item.get("poster") or parent.get("poster") or ""
        if not isinstance(poster,str) or urlsplit(poster).hostname!="archive.org": poster=""
        source=item.get("source_url") or parent.get("source_url") or ""
        src=("nexus-licensed-vod","https://dearbulut.github.io/iptv/api/v1/vod.json","world",kind,False,"https://github.com/dearbulut/iptv")
        metadata=""
        if kind=="series":
            metadata=' series-title="'+safe_attr(parent.get("title"))+'" episode-title="'+safe_attr(item.get("title"))+'"'
            if isinstance(item.get("season"),int) and isinstance(item.get("episode"),int):
                metadata+=' season-number="'+str(item["season"])+'" episode-number="'+str(item["episode"])+'"'
        head='#EXTINF:-1'+metadata+' tvg-id="'+safe_attr(item.get("id"))+'" tvg-logo="'+safe_attr(poster)+'" audio-language="'+safe_attr(langs)+'" subtitle-language="'+safe_attr(subs)+'" license="'+safe_attr(lic["url"])+'" source-url="'+safe_attr(source)+'",'+title
        rows.extend(parse("#EXTM3U\n"+head+"\n"+url+"\n",src))
    if not isinstance(data,dict): raise ValueError("unexpected VOD catalog format")
    for m in data.get("movies",[]):
        if isinstance(m,dict): append(m,"movie")
    for show in data.get("series",[]):
        if not isinstance(show,dict): continue
        for ep in show.get("episodes",[]):
            if isinstance(ep,dict): append(ep,"series",show)
    return rows
def discover_vod():
    # Refresh only a reviewed public catalogue daily; never import arbitrary search results.
    CACHE.mkdir(exist_ok=True)
    cache=CACHE/"nexus-vod-discovery-v1.json"
    now=dt.datetime.now(dt.timezone.utc).timestamp()
    try: old=json.loads(cache.read_text(encoding="utf8"))
    except Exception: old={}
    if old and now-old.get("time",0)<86400:
        rows=old.get("rows",[])
        return rows,{"source":"nexus-licensed-vod","state":"cached_daily","entries":len(rows)}
    try:
        rows=nexus_vod_rows(json.loads(fetch("https://dearbulut.github.io/iptv/api/v1/vod.json")))
        if not rows: raise ValueError("no licensed direct media entries")
        cache.write_text(json.dumps({"time":now,"rows":rows},ensure_ascii=False),encoding="utf8")
        return rows,{"source":"nexus-licensed-vod","state":"fresh","entries":len(rows)}
    except Exception as e:
        rows=old.get("rows",[])
        return rows,{"source":"nexus-licensed-vod","state":"cached" if rows else "failed","entries":len(rows),"error":str(e)[:160]}

def response_score(r):
    # Prefer confirmed current media over an untested HD label or failed URL.
    return (0 if r.get("responded") else 2 if r.get("checked_response") else 1,
            r["rank"],not r["checked"],-r["quality"])


# Exact media edition paired with its public Commons TimedText track.
# Preserve attribution via source and subtitle pages; do not republish subtitles.
SUBTITLED_COMMONS = [
 ("Tears of Steel (2012)", "Tears of Steel in 4k - Official Blender Foundation release.webm", "pt-br", "https://creativecommons.org/licenses/by/3.0/"),
 ("Sintel (2010)", "Sintel movie - Blender Fondation.ogv", "pt", "https://creativecommons.org/licenses/by/3.0/"),
 ("Elephants Dream (2006)", "Elephants Dream 1024.avi.to63.5w720vbr1760soft-targetabr112.ogv", "pt", "https://creativecommons.org/licenses/by/2.5/"),
]

def timedtext_url(file,lang):
    return "https://commons.wikimedia.org/w/api.php?"+urlencode({"action":"timedtext","title":"File:"+file,"lang":lang,"trackformat":"srt"})

def subtitle_format_ok(text):
    # Accept only timed subtitle data, not a successful HTML/JSON error page.
    return bool(re.search(r"(?m)^\s*\d{1,2}:\d{2}:\d{2}[,.]\d{3}\s+-->\s+\d{1,2}:\d{2}:\d{2}[,.]\d{3}",text.lstrip("\ufeff")))

def international_commons_rows():
    out=[]
    for title,file,lang,lic in SUBTITLED_COMMONS:
        page="https://commons.wikimedia.org/wiki/File:"+quote(file.replace(" ","_"),safe="")
        url="https://commons.wikimedia.org/wiki/Special:FilePath/"+quote(file.replace(" ","_"),safe="")
        sub=timedtext_url(file,lang)
        attribution="https://commons.wikimedia.org/wiki/TimedText:"+quote(file.replace(" ","_")+"."+lang+".srt",safe="")
        src=("commons-international",page,"world","movie",False,page)
        body='#EXTM3U\n#EXTINF:-1 author="Blender Foundation" license="'+lic+'" source-url="'+page+'",'+title+'\n'+url+'\n'
        for r in parse(body,src):
            r["subtitle_candidate"]={"url":sub,"language":lang,"source":attribution}
            out.append(r)
    return out

def commons_catalog():
    records=json.loads(Path(__file__).with_name("commons-ptbr.json").read_text(encoding="utf8"))
    for item in records:
        file=item["file"]
        url=item["url"]
        if not url.startswith("https://upload.wikimedia.org/wikipedia/commons/") or unquote(url.rsplit("/",1)[-1]).replace("_"," ")!=file:
            raise ValueError("Arquivo do Commons divergente: "+file)
        page="https://commons.wikimedia.org/wiki/File:"+quote(file.replace(" ","_"),safe="")
        show=item.get("show","")
        kind="series" if show else "movie"
        attrs={"author":item["author"],"license":item["license"],"source-url":page}
        if show: attrs.update({"series-title":show,"episode-title":item["title"]})
        head="#EXTINF:-1"+"".join(f' {k}="{safe_attr(v)}"' for k,v in attrs.items())
        src=("commons-ptbr",page,"world",kind,False,page)
        for r in parse("#EXTM3U\n"+head+","+item["title"]+"\n"+url+"\n",src):
            r["commons_file"]=file
            r["duration"]=item["duration"]
            r["intertitles"]=item.get("intertitles",False)
            if item.get("translation"):
                r["translation"]=item["translation"]
                r["automatic_ptbr"]=item.get("automatic_ptbr",False)
                r["descriptive_ptbr"]=item.get("descriptive_ptbr",False)
            yield r

def sufficient_track(text,duration,intertitles=False):
    from legendas_pessoais import safe_subtitle
    try: _,end=safe_subtitle(text.encode("utf8"))
    except ValueError: return False
    if intertitles:
        # Silent films have long passages without dialogue cards. Require
        # coverage near the end and throughout the running time.
        from legendas_pessoais import STAMP
        starts=[int(m[1])*3600+int(m[2])*60+int(m[3]) for m in STAMP.finditer(text)]
        return (duration*.90<=end<=duration+10 and len(starts)>=max(4,duration//120)
                and {int(4*t/duration) for t in starts} >= {0,1,2,3})
    return duration*.65<=end<=duration+10 and text.count("-->")>=max(2,duration//90)

def commons_tracks(rows):
    # Read the public TimedText revisions in batches. Store only validation
    # results, never subtitle text. Failed lookups are retried next run.
    path=CACHE/"commons-tracks-v1.json"
    try: cache=json.loads(path.read_text(encoding="utf8"))
    except (ValueError,OSError): cache={}
    now=time.time()
    names={"TimedText:"+r["commons_file"]+".pt-br.srt":r for r in rows if not r.get("translation")}
    for name,r in names.items():
        if cache.get(name,{}).get("intertitles",False)!=r.get("intertitles",False):
            cache.pop(name,None)
    due=[t for t in names if now-cache.get(t,{}).get("time",0)>7*86400]
    for start in range(0,len(due),10):
        if start: time.sleep(3)
        query={"action":"query","prop":"revisions","rvprop":"content","rvslots":"main",
               "titles":"|".join(due[start:start+10]),"format":"json","formatversion":2}
        try:
            data=json.loads(fetch("https://commons.wikimedia.org/w/api.php?"+urlencode(query)))
            for p in data["query"]["pages"]:
                name=p["title"]
                if name not in names: continue
                text=p.get("revisions",[{}])[0].get("slots",{}).get("main",{}).get("content","")
                cards=names[name].get("intertitles",False)
                cache[name]={"time":now,"intertitles":cards,"ok":sufficient_track(text,names[name]["duration"],cards)}
        except (ValueError,OSError,KeyError,IndexError): break
    CACHE.mkdir(exist_ok=True)
    path.write_text(json.dumps(cache),encoding="utf8")
    count=0
    for r in rows:
        if not r.get("translation"): continue
        name=r["translation"]
        if not re.fullmatch(r"[a-z0-9-]+",name): raise ValueError("Nome de tradução inválido")
        relative="legendas-livres/"+name+".pt-BR.srt"
        text=(Path(__file__).parent/"public"/relative).read_text(encoding="utf8")
        if not sufficient_track(text,r["duration"],r["intertitles"]):
            raise ValueError("Tradução incompleta: "+name)
        url="https://raw.githubusercontent.com/barretospti/iptv-unified-br/main/public/"+relative
        r["external_subtitle"]={"language":"pt-br","url":url,"source":"https://github.com/barretospti/iptv-unified-br/tree/main/public/legendas-livres"}
        r["sub"]=True
        r["rank"]=2
        r["extra"].append("#EXTVLCOPT:sub-file="+url)
        count+=1
    for title,r in names.items():
        d=cache.get(title,{})
        if not d.get("ok") or now-d["time"]>14*86400: continue
        url=timedtext_url(r["commons_file"],"pt-br")
        r["external_subtitle"]={"language":"pt-br","url":url,"source":"https://commons.wikimedia.org/wiki/"+quote(title.replace(" ","_"),safe=":")}
        r["sub"]=True
        r["rank"]=2
        r["extra"].append("#EXTVLCOPT:sub-file="+url)
        count+=1
    return count

def archive_subtitle_candidates(media, metadata):
    # Match the exact filename stem, including episode number and edition.
    # Never use a subtitle just because its title resembles the film.
    p=urlsplit(media)
    if p.hostname!="archive.org" or not p.path.startswith("/download/"): return []
    bits=unquote(p.path).split("/",3)
    if len(bits)!=4: return []
    item, filename=bits[2],bits[3]
    stem=filename.rsplit(".",1)[0]
    matches=[]
    for f in metadata.get("files",[]):
        if not isinstance(f,dict): continue
        name=f.get("name","")
        if not isinstance(name,str): continue
        match=re.fullmatch(re.escape(stem)+r"[._ -](pt[-_]?br|pt[-_]?pt|por[-_]?br|por|pt|portuguese|portugues)\.(srt|vtt)",name,re.I)
        if not match: continue
        lang=match.group(1).lower().replace("_","-")
        if lang not in ("ptbr","pt-br","por-br","porbr"): continue
        lang="pt-br"
        matches.append({"url":"https://archive.org/download/"+quote(item,safe="")+"/"+quote(name,safe="/"),"language":lang,"source":"https://archive.org/details/"+quote(item,safe="")})
    return sorted(matches,key=lambda x:x["language"]!="pt-br")

def subtitle_audit(rows):
    CACHE.mkdir(exist_ok=True)
    path=CACHE/"subtitle-links-ptbr-v2.json"
    try: cache=json.loads(path.read_text(encoding="utf8"))
    except Exception: cache={}
    now=dt.datetime.now(dt.timezone.utc).timestamp()
    def key(r): return hashlib.sha256(r["url"].encode()).hexdigest()
    def due(r):
        return now-cache.get(key(r),{}).get("time",0)>7*86400
    # Only explicitly licensed VOD and curated Commons works.
    pool={r["url"]:r for r in rows if r["kind"] in ("movie","series") and (r.get("subtitle_candidate") or (r["source"]=="nexus-licensed-vod" and archive_media(r["url"])))}
    candidates=sorted((r for r in pool.values() if due(r)),key=lambda r:(not bool(r.get("subtitle_candidate")),bool(r["pt"] or r["sub"]),cache.get(key(r),{}).get("time",0)))[:80]
    def inspect(r):
        found=[]
        try:
            if r.get("subtitle_candidate"): found=[r["subtitle_candidate"]] if r["subtitle_candidate"]["language"].lower()=="pt-br" else []
            else:
                item=unquote(urlsplit(r["url"]).path).split("/",3)[2]
                data=json.loads(fetch("https://archive.org/metadata/"+quote(item,safe=""),limit=4*1024*1024))
                found=archive_subtitle_candidates(r["url"],data)
            for sub in found[:2]:
                raw=fetch(sub["url"],limit=1024*1024)
                if subtitle_format_ok(raw):
                    return key(r),{"time":now,"track":sub}
        except Exception: pass
        return key(r),{"time":now}
    with cf.ThreadPoolExecutor(max_workers=5) as executor:
        cache.update(executor.map(inspect,candidates))
    cache={k:v for k,v in cache.items() if k in {key(r) for r in pool.values()}}
    path.write_text(json.dumps(cache,ensure_ascii=False),encoding="utf8")
    for r in rows:
        track=cache.get(key(r),{}).get("track")
        if track and track.get("language","").lower()=="pt-br":
            r["external_subtitle"]=track
            r["sub"]=True
            if not r["pt"]: r["rank"]=2
            r["extra"]=[x for x in r["extra"] if not x.lower().startswith("#extvlcopt:sub-file=")]
            r["extra"].append("#EXTVLCOPT:sub-file="+track["url"])
    return {"consultados_nesta_execucao":len(candidates),"links_confirmados":sum(v.get("track",{}).get("language","").lower()=="pt-br" for v in cache.values()),"itens_consultados":len(cache)}

def publish_subtitle_index(rows):
    records=[]
    for r in rows:
        t=r.get("external_subtitle")
        if t: records.append({"titulo":r["title"],"tipo":r["kind"],"video":r["url"],"legenda":t["url"],"idioma":t["language"],"fonte_legenda":t["source"],"licenca_video":r["attrs"].get("license",""),"fonte_video":r["attrs"].get("source-url","")})
    (OUT/"legendas.json").write_text(json.dumps(records,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    return records


OS_BASE="https://api.opensubtitles.com/api/v1"
# Explicit season/episode conventions used by media libraries.
EP_PATTERNS=[
 r"(?<![a-z0-9])s(?:eason)?[ ._-]*(\d{1,2})[ ._-]*e(?:p(?:isode)?)?[ ._-]*(\d{1,3})(?!\d)",
 r"(?<![a-z0-9])(\d{1,2})[ ._-]*x[ ._-]*(\d{1,3})(?!\d)",
 r"(?<![a-z0-9])t(?:emporada)?[ ._-]*(\d{1,2})[ ._-]*(?:e|ep|epis[oó]dio)[ ._-]*(\d{1,3})(?!\d)",
 r"(?<![a-z0-9])season[ ._-]*(\d{1,2})[ ._-]*(?:episode|ep)[ ._-]*(\d{1,3})(?!\d)",
]
def episode_code(text):
    for rx in EP_PATTERNS:
        m=re.search(rx,text,re.I)
        if not m: continue
        # Packs and combined episodes need their own exact subtitle; do not
        # identify them as an ordinary single episode.
        if re.match(r"\s*(?:e\d+|[-–][ ._]*(?:s\d+e|e|x)?\d+)",text[m.end():],re.I):
            return None
        return (int(m[1]),int(m[2]),m.start())
    return None

# Curadoria editorial inicial. Não representa notas de usuários ou de crítica.
HIGHLIGHTS = (
    "Night of the Living Dead", "His Girl Friday", "Detour", "Safety Last",
    "Vampyr", "The Big Combo", "Carnival of Souls", "The Stranger",
    "The Fall of the House of Usher", "The Little Shop of Horrors",
    "House on Haunted Hill", "Sita Sings the Blues", "He Walked by Night",
    "The Private Life of Henry VIII", "Penny Serenade", "Terror by Night",
    "Bonanza", "The Lone Ranger", "The Adventures of Sherlock Holmes",
    "Four Star Playhouse", "Man with a Camera", "Tate",
)
EDITORIAL={os_key:i for i,os_key in enumerate(norm(t) for t in HIGHLIGHTS)}

def editorial_rank(q):
    if not q: return len(EDITORIAL)+1
    name=q.get("_parent_title",q["query"])
    return EDITORIAL.get(norm(name.replace("_"," ")),len(EDITORIAL))

def series_name(name):
    name=re.sub(r"\s+(?:public domain episodes|TV Show|\d+ episodes|Season \d+(?: \(\d{4}\))?|(?:- )?(?:the )?complete series|\(complete series\))$","",name,flags=re.I)
    return re.sub(r"\s+(?:\((?:TV Series )?\d{4}(?:[-–]\d{4})?(?: TV series)?\)|\[\d{4}\])$","",name,flags=re.I).strip()

def os_query(r):
    title=r["title"].strip()
    if r["kind"]=="movie":
        title=re.sub(r"\s+-\s+restored$","",title,flags=re.I)
        m=re.fullmatch(r"(.+?)(?:\s*\(\s*|\s+-\s+)(18\d{2}|19\d{2}|20\d{2})\)?",title)
        if not m: return None
        name=re.sub(r"\(\s*"+m[2]+r"\)(?:\s*(?:\[HD\]|English FULL HD))?$","",m[1],flags=re.I)
        name=re.sub(r"\s*\((?:720p HD|"+m[2]+r" Silent, B/W, Short, Comedy)\)$","",name,flags=re.I)
        name=name.replace("_"," ").strip()
        if not name: return None
        return {"query":name,"year":int(m[2]),"type":"movie","languages":"pt-br"}
    if r["kind"]!="series": return None
    a=r.get("attrs",{})
    filename=unquote(urlsplit(r.get("url","")).path.rsplit("/",1)[-1])
    show=series_name(a.get("series-title","").strip())
    episode=a.get("episode-title","").strip()
    season=a.get("season-number","")
    number=a.get("episode-number","")
    if show and str(season).isdigit() and str(number).isdigit():
        return {"query":show,"season_number":int(season),"episode_number":int(number),"type":"episode","languages":"pt-br"}
    m=re.fullmatch(r"(.+?)\s+-\s+Episódio\s+(\d+)\s+-\s+(.+)",title,re.I)
    if m:
        show=show or series_name(m[1])
        episode=episode or m[3].strip()
    code=episode_code(title)
    if code:
        show=show or series_name(title[:code[2]].strip(" ._-–"))
    else:
        code=episode_code(filename)
    if code and show:
        return {"query":show,"season_number":code[0],"episode_number":code[1],"type":"episode","languages":"pt-br"}
    if not show or not episode: return None
    if len(os_title_key(episode))<5 or re.fullmatch(r"(?:episodio|episode|ep|part|parte)?\s*\d+",norm(episode)): return None
    if os_title_key(episode)==os_title_key(show): return None
    return {"query":episode,"_parent_title":show,"_episode_title":episode,"type":"episode","languages":"pt-br"}

def os_search_variants(params):
    # First use the structured API query. Then try the conventional release
    # string, or both names for episodes without original season numbering.
    p={k:v for k,v in params.items() if not k.startswith("_")}
    yield p
    if params["type"]!="episode": return
    if "_episode_title" in params:
        yield dict(p,query=params["_parent_title"]+" "+params["_episode_title"])
    else:
        show=params["query"]
        tag=f"S{params['season_number']:02d}E{params['episode_number']:02d}"
        yield dict(p,query=show+" "+tag)
        yield dict(p,query=show+" "+str(params["season_number"])+"x"+str(params["episode_number"]).zfill(2))

def os_title_key(t):
    return re.sub(r"[^a-z0-9]+"," ",norm(str(t or ""))).strip()

def os_matches(params, data):
    results=[]
    for row in data.get("data",[]):
        a=row.get("attributes",{})
        f=a.get("feature_details",{})
        if a.get("language","").lower()!="pt-br" or a.get("foreign_parts_only"): continue
        if a.get("ai_translated") or a.get("machine_translated"): continue
        if params["type"]=="movie":
            if str(f.get("feature_type","")).lower()!="movie": continue
            if os_title_key(f.get("title"))!=os_title_key(params["query"]) and os_title_key(f.get("movie_name"))!=os_title_key(params["query"]): continue
            if str(f.get("year"))!=str(params["year"]): continue
        else:
            if str(f.get("feature_type","")).lower()!="episode": continue
            if os_title_key(f.get("parent_title"))!=os_title_key(params.get("_parent_title",params["query"])): continue
            if "_episode_title" in params:
                if os_title_key(f.get("title"))!=os_title_key(params["_episode_title"]): continue
                if not isinstance(f.get("season_number"),int) or not isinstance(f.get("episode_number"),int): continue
            elif str(f.get("season_number"))!=str(params["season_number"]) or str(f.get("episode_number"))!=str(params["episode_number"]): continue
        for file in a.get("files",[])[:1]:
            file_id=file.get("file_id")
            if not isinstance(file_id,int) or file_id<=0: continue
            page=a.get("url","")
            if not isinstance(page,str) or urlsplit(page).hostname not in ("www.opensubtitles.com","opensubtitles.com") or urlsplit(page).scheme!="https": page=""
            results.append({"file_id":file_id,"idioma":"pt-br","arquivo":str(file.get("file_name",""))[:300],"release":str(a.get("release",""))[:300],"pagina":page,"downloads":a.get("download_count",0),"hash_match":bool(a.get("moviehash_match")),"temporada":f.get("season_number"),"episodio":f.get("episode_number")})
    return sorted(results,key=lambda x:(not x["hash_match"],-int(x["downloads"] or 0)))[:3]


DAILY_TARGET={"movie":50,"series":50}

def vod_title_key(r):
    if r["kind"] not in DAILY_TARGET: return None
    if r.get("commons_file") and r["kind"]=="series":
        return "series:"+os_title_key(r["attrs"]["series-title"])
    q=os_query(r)
    if q:
        if r["kind"]=="movie": return "movie:"+os_title_key(q["query"])+":"+str(q["year"])
        return "series:"+os_title_key(q.get("_parent_title",q["query"]))
    if r["kind"]=="series": return None
    name=os_title_key(r["title"])
    return "movie:"+name if name else None

def curation_targets():
    root=Path(__file__).parent
    shows=json.loads((root/"series-alvo.json").read_text(encoding="utf8"))
    shorts=json.loads((root/"minisséries-alvo.json").read_text(encoding="utf8"))
    return ([t for t in shows if not t.get("minisserie")],
            [t for t in shows if t.get("minisserie")]+shorts)

def target_aliases(targets):
    return {os_title_key(name):os_title_key(t["titulo"])
            for t in targets for name in (t["titulo"],t.get("alternativo")) if name}

def balanced_queue(items, limit=80):
    # One slot per query. Keep the first episode of each show ahead of repeats.
    regular,short=curation_targets()
    mini=target_aliases(short)
    aliases={**target_aliases(regular),**mini}
    groups=[[],[],[]]
    repeats=[[],[],[]]
    seen=set()
    for item in items:
        q=item[1]
        if q["type"]=="movie":
            groups[0].append(item)
        elif q["type"]=="episode":
            key=os_title_key(q.get("_parent_title",q["query"]))
            name=aliases.get(key,key)
            (repeats if name in seen else groups)[2 if key in mini else 1].append(item)
            seen.add(name)
    queues=[iter(a+b) for a,b in zip(groups,repeats)]
    # Unfilled mini slots return to films, preserving 80/20 without minis.
    cycle=(0,0,0,0,1,0,0,2,0,1)
    selected=[]
    for i in range(limit):
        preferred=cycle[i%len(cycle)]
        for group in (preferred,0,1,2):
            item=next(queues[group],None)
            if item is not None:
                selected.append(item)
                break
        else:
            break
    return selected

def series_targets():
    regular,short=curation_targets()
    return {"series:"+key:"series:"+name for key,name in target_aliases(regular+short).items()}

def growth_key(row,targets):
    key=vod_title_key(row)
    if row["kind"]!="series": return key
    # The general playlist includes unrelated shows. Count only curated
    # series with an identified episode, merging localized names.
    query=os_query(row)
    if not query or not query.get("episode_number"): return None
    return targets.get(key)

def daily_growth(rows):
    # Durable ledger lives with public outputs, not in the evictable Actions cache.
    # Only actual VOD in the primary playlist with explicit PT-BR subtitle evidence
    # counts. A continuous TV channel or a search result does not count.
    path=OUT/"meta-diaria.json"
    today=(dt.datetime.now(dt.timezone.utc)-dt.timedelta(hours=3)).date().isoformat()
    try: old=json.loads(path.read_text(encoding="utf8"))
    except Exception: old={}
    known=old.get("titulos_registrados",{})
    targets=series_targets()
    current={}
    for r in rows:
        k=growth_key(r,targets)
        if not k or not r.get("sub") or not r.get("responded"): continue
        current.setdefault(k,{"titulo":r["title"],"tipo":r["kind"]})
    # Initial catalogue is baseline, not a fabricated daily gain.
    if not old:
        known={k:dict(v,primeira_data="baseline") for k,v in current.items()}
    else:
        for k,v in current.items():
            if k not in known: known[k]=dict(v,primeira_data=today)
    new=[v for k,v in known.items() if v["primeira_data"]==today and k in current]
    counts={kind:sum(v["tipo"]==kind for v in new) for kind in DAILY_TARGET}
    totals={kind:sum(v["tipo"]==kind for v in current.values()) for kind in DAILY_TARGET}
    report={"data_brasilia":today,"meta":DAILY_TARGET,"novos_confirmados":counts,
        "faltam":{k:max(0,DAILY_TARGET[k]-counts[k]) for k in DAILY_TARGET},
        "total_disponivel_com_legenda_ptbr":totals,
        "novos_titulos":new,"titulos_registrados":known,
        "criterio":"VOD na playlist com resposta de mídia e legenda PT-BR. Séries da seleção com episódio numerado, contadas uma vez por obra. Sincronização integral não garantida."}
    path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    return {k:v for k,v in report.items() if k!="titulos_registrados"}

def shortlist(records, by_url, verified):
    def rank(row):
        r=by_url[row["video"]]
        hit=row["candidatas"][0]
        return (editorial_rank(os_query(r)),not hit.get("hash_match"),
                -int(hit.get("downloads") or 0),-r.get("quality",0),row["titulo"])
    records.sort(key=rank)
    selected=[]
    seen=set()
    counts=dict.fromkeys(DAILY_TARGET,0)
    for row in records:
        kind=row["tipo"]
        key=vod_title_key(by_url[row["video"]])
        if not key or key in seen or counts[kind]>=DAILY_TARGET[kind] or row["video"] not in verified:
            continue
        counts[kind]+=1
        seen.add(key)
        selected.append(row)
    return selected,counts

def verified_candidates(records):
    import legendas_pessoais as lp
    path=CACHE/"midias-pessoais-v1.json"
    try: cache=json.loads(path.read_text(encoding="utf8"))
    except (OSError,ValueError): cache={}
    now=time.time()
    urls=list(dict.fromkeys(r["video"] for r in records if lp.candidate(r)))
    due=[u for u in urls if now-cache.get(u,{}).get("time",0)>=86400]
    def check(url):
        try:
            ok=lp.licensed_media(url,{}) and probe({"url":url})=="resposta_midia"
        except (ValueError,OSError,KeyError,TypeError):
            ok=False
        return url,{"time":now,"ok":ok}
    with cf.ThreadPoolExecutor(max_workers=5) as executor:
        cache.update(executor.map(check,sorted(due,key=lambda u:cache.get(u,{}).get("time",0))[:100]))
    cache={u:cache[u] for u in urls if u in cache}
    path.write_text(json.dumps(cache),encoding="utf8")
    return {u for u,d in cache.items() if d["ok"] and now-d["time"]<86400}

def movie_ratings():
    ids=json.loads(Path(__file__).with_name("filmes-imdb.json").read_text(encoding="utf8"))
    wanted={x.encode() for x in ids.values()}
    CACHE.mkdir(exist_ok=True)
    path=CACHE/"imdb-ratings.tsv.gz"
    def read(path):
        values={}
        with gzip.open(path,"rb") as data:
            if not data.readline().startswith(b"tconst\taverageRating\t"):
                raise ValueError("Formato IMDb inesperado")
            for line in data:
                code,score,_=line.split(b"\t")
                if code in wanted: values[code.decode()]=float(score)
        if len(values)<len(wanted)//2: raise ValueError("Dados IMDb incompletos")
        return {k:values[v] for k,v in ids.items() if v in values}
    # Revalidar na publicação para que a cache de ontem não mantenha filmes abaixo do corte.
    if (path.exists() and os.environ.get("GITHUB_EVENT_NAME")!="push"
            and time.time()-path.stat().st_mtime<3*3600):
        return read(path)
    tag=path.with_suffix(".etag")
    request=urllib.request.Request("https://datasets.imdbws.com/title.ratings.tsv.gz")
    try:
        if path.exists() and tag.exists():
            request.add_header("If-None-Match",tag.read_text(encoding="utf8").strip())
        tmp=path.with_suffix(".part")
        with urllib.request.urlopen(request,timeout=45) as response:
            etag=response.headers.get("ETag")
            tmp.write_bytes(response.read(32*1024*1024))
        ratings=read(tmp)
        tag.unlink(missing_ok=True)
        tmp.replace(path)
        if etag: tag.write_text(etag,encoding="utf8")
        return ratings
    except urllib.error.HTTPError as exc:
        if not path.exists(): raise
        if exc.code==304: path.touch()
        else: print("IMDb indisponível, usando última base validada",exc.code)
        return read(path)
    except (ValueError,OSError,EOFError):
        if path.exists(): return read(path)
        raise

def movie_filter(r,ratings,review):
    if r["kind"]!="movie": return True
    key=vod_title_key(r)
    score=ratings.get(key)
    if score is not None and score>=7.0: return True
    review[key]={"titulo":r["title"],"motivo":"sem_nota_confirmada" if score is None else "abaixo_de_7"}
    return False

def opensubtitles_audit(rows,ratings,review):
    key=os.environ.get("OPENSUBTITLES_API_KEY","").strip()
    ua=os.environ.get("OPENSUBTITLES_USER_AGENT","IPTVUnifiedBR v1.0").strip()
    CACHE.mkdir(exist_ok=True)
    path=CACHE/"opensubtitles-search-v1.json"
    try: cache=json.loads(path.read_text(encoding="utf8"))
    except Exception: cache={}
    now=dt.datetime.now(dt.timezone.utc).timestamp()
    pool={}
    for r in rows:
        # Search only the reviewed, licensed VOD candidates. A search hit does not
        # establish sync with the exact video or permission to republish a subtitle.
        if r["kind"] not in ("movie","series") or r["source"] not in ("nexus-licensed-vod","commons-international","commons-br"): continue
        if r["pt"] or r["sub"] or r.get("persistent_failure"): continue
        params=os_query(r)
        if params: pool[r["url"]]=(r,params)
    def cachekey(params): return json.dumps(params,sort_keys=True,ensure_ascii=False)
    queue={}
    for _,params in pool.values():
        k=cachekey(params)
        if now-cache.get(k,{}).get("time",0)>=30*86400: queue[k]=params
    done=0
    requests=0
    state="aguardando_api_key" if not key else "ok"
    if key:
        ordered=sorted(queue.items(),key=lambda pair:(editorial_rank(pair[1]),"_episode_title" in pair[1],pair[1].get("season_number",0),pair[1].get("episode_number",0)))
        for k,params in balanced_queue(ordered,80):
            try:
                hits=[]
                for variant in os_search_variants(params):
                    if requests>=160: break
                    url=OS_BASE+"/subtitles?"+urlencode(sorted(variant.items()))
                    req=urllib.request.Request(url,headers={"Api-Key":key,"User-Agent":ua,"Accept":"application/json"})
                    requests+=1
                    with urllib.request.urlopen(req,timeout=8) as res:
                        data=json.loads(res.read(2*1024*1024))
                    hits=os_matches(params,data)
                    time.sleep(0.3)
                    if hits: break
                cache[k]={"time":now,"matches":hits}
                done+=1
                if requests>=160: break
            except urllib.error.HTTPError as e:
                state="http_"+str(e.code)
                if e.code in (401,403,406,429): break
            except Exception:
                state="erro_de_conexao"
                break
        path.write_text(json.dumps(cache,ensure_ascii=False),encoding="utf8")
    records=[]
    for r,params in pool.values():
        hits=cache.get(cachekey(params),{}).get("matches",[])
        if hits and movie_filter(r,ratings,review):
            records.append({"titulo":r["title"],"tipo":r["kind"],"video":r["url"],"candidatas":hits,"estado":"sincronizacao_e_download_pendentes"})
    selected,counts=shortlist(records,{u:r for u,(r,_) in pool.items()},verified_candidates(records))
    (OUT/"prioridades-ptbr.json").write_text(json.dumps(selected,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    (OUT/"opensubtitles-ptbr.json").write_text(json.dumps(records,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    distinct={"movie":set(),"series":set()}
    for r,params in pool.values():
        if cache.get(cachekey(params),{}).get("matches"):
            k=vod_title_key(r)
            if k: distinct[r["kind"]].add(k)
    series_input=[r for r in rows if r["kind"]=="series" and r["source"]=="nexus-licensed-vod"]
    series_report={"episodios_na_fonte":len({r["url"] for r in series_input}),"episodios_identificaveis":len({r["url"] for r in series_input if os_query(r)}),"exemplos_sem_identificacao":[r["title"] for r in series_input if not os_query(r)][:12]}
    eligible_counts={kind:len({vod_title_key(r) for r,_ in pool.values() if r["kind"]==kind and vod_title_key(r)}) for kind in DAILY_TARGET}
    return {"prioridades_pessoais":counts,"diagnostico_series":series_report,"elegiveis_distintos_por_tipo":eligible_counts,"estado":state,"consultas_nesta_execucao":done,"requisicoes_http":requests,"titulos_elegiveis":len(pool),"titulos_com_candidatas":len(records),"candidatos_distintos_por_tipo":{k:len(v) for k,v in distinct.items()},"downloads":0}

def checkpoint(report):
    g=report["meta_diaria"]
    os_info=report["opensubtitles"]
    lines=["# Progresso do IPTV BR","",f"Última geração em {report['updated_utc']} (UTC). Metas de {g['data_brasilia']} em Brasília.","",
           "| Categoria | Meta | Novos confirmados | Faltam | Fila pessoal |",
           "|---|---:|---:|---:|---:|"]
    for k,label in (("movie","Filmes"),("series","Séries distintas")):
        lines.append(f"| {label} | {g['meta'][k]} | {g['novos_confirmados'][k]} | {g['faltam'][k]} | {os_info['prioridades_pessoais'][k]} |")
    c=report["counts"]
    lines.extend(["",f"Mídia ou manifesto com resposta em {c['verificados']} de {c['playlist']} itens.",
        f"Busca no OpenSubtitles em estado `{os_info['estado']}` com {os_info['consultas_nesta_execucao']} consultas nesta rodada.",
        "A fila pessoal contém candidatos com licença indicada e resposta de mídia. A sincronia ainda precisa ser conferida.",
        "", "## Retomada", "",
        "1. Consultar [o plano](../RETOMADA.md) e os [resultados da rodada](status.json).",
        "2. Revisar [a fila pessoal](prioridades-ptbr.json) e testar a legenda no aparelho.",
        "3. Ampliar fontes com permissão e legenda PT-BR, começando pela categoria com maior déficit.",
        "4. Revisar as falhas de mídia e conferir [os títulos novos](meta-diaria.json) após publicar.",
        "", "A próxima execução continua pelas consultas pendentes do cache e pelo histórico de títulos já registrados."])
    (OUT/"PROGRESSO.md").write_text("\n".join(lines)+"\n",encoding="utf8")

def main():
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        loaded=list(pool.map(load,SOURCES))
    extra=commons_rows()
    loaded.append((extra,{"source":"commons-br","state":"curated","entries":len(extra)}))
    loaded.append(discover_vod())
    international=international_commons_rows()
    loaded.append((international,{"source":"commons-international","state":"curated","entries":len(international)}))
    curated=list(commons_catalog())
    tracks=commons_tracks(curated)
    loaded.append((curated,{"source":"commons-ptbr","state":"curated","entries":len(curated),"tracks":tracks}))
    imported=[r for batch,_ in loaded for r in batch]
    allowed=[r for r in imported if eligible(r)]
    candidates=[r for r in allowed if r["kind"] in ("movie","series") or brazilian_live(r)]
    audit=quality_audit(candidates)
    subtitles=subtitle_audit(candidates)
    subtitles["links_confirmados"]+=tracks
    rows=merge([r for r in candidates if not r.get("persistent_failure")])
    dedup={"importadas":len(imported),"excluidas_por_filtro":len(imported)-len(allowed),"duplicadas_removidas":len([r for r in candidates if not r.get("persistent_failure")])-len(rows),"fora_escopo_previo":len(allowed)-len(candidates),"falhas_persistentes":sum(bool(r.get("persistent_failure")) for r in candidates)}
    if not any(r["br"] and r["kind"]=="live" for r in rows):
        raise SystemExit("No Brazilian live channels: preserving previous published playlists")
    OUT.mkdir(exist_ok=True)
    ratings=movie_ratings()
    review={}
    os_report=opensubtitles_audit(candidates,ratings,review)
    rows.sort(key=lambda r:(r["rank"],not r["responded"],r["kind"]!="live",norm(r["group"]),norm(r["title"])))
    all_rows=rows
    rows=[r for r in all_rows if selected_for_brazil(r)]
    dedup["excluidas_por_escopo_idioma"]=len(all_rows)-len(rows)
    excluded={}
    rows=[r for r in rows if movie_filter(r,ratings,excluded)]
    dedup["filmes_fora_do_corte"]=len(excluded)
    (OUT/"revisao-filmes.json").write_text(json.dumps({"catalogo":excluded,"candidatos":review},indent=2,ensure_ascii=False,sort_keys=True)+"\n",encoding="utf8")
    subtitle_records=publish_subtitle_index(rows)
    growth=daily_growth(rows)
    targets,checks=target_report(rows)
    (OUT/"canais-monitorados.json").write_text(json.dumps(targets,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    filters={
      "playlist":lambda r:True,
      "brasil":lambda r:r["br"] and r["kind"]=="live",
      "portugues":lambda r:(r["br"] and r["kind"] in ("live","radio")) or r["pt"] or r["sub"],
      "esportes":lambda r:simple_group(r)=="Esportes",
      "lutas":lambda r:r["kind"]=="live" and category(r)=="Esportes - Lutas",
      "futebol":lambda r:r["kind"]=="live" and category(r)=="Esportes - Futebol",
      "cinema":lambda r:r["kind"]=="live" and category(r) in ("Cinema ao vivo","Filmes"),
      "monitorados-respondendo":lambda r:checks.get(r["url"]) in ("manifesto_hls","resposta_midia"),
      "verificados":lambda r:r["responded"] or checks.get(r["url"]) in ("manifesto_hls","resposta_midia"),
      "brasil-verificados":lambda r:r["br"] and r["kind"]=="live" and (r["responded"] or checks.get(r["url"]) in ("manifesto_hls","resposta_midia")),
      "filmes-pt":lambda r:r["kind"]=="movie" and (r["pt"] or r["sub"]),
      "series-pt":lambda r:r["kind"]=="series" and (r["pt"] or r["sub"]),
      "vod-pt-confirmado":lambda r:r["kind"] in ("movie","series") and (r["audio_pt_confirmado"] or r["legenda_pt_confirmada"]),
      "vod-idioma-desconhecido":lambda r:False,
      "filmes":lambda r:r["kind"]=="movie",
      "canais-filmes":lambda r:simple_group(r)=="Canais de filmes",
      "filmes-vod":lambda r:r["kind"]=="movie",
      "vod-legendado-externo":lambda r:bool(r.get("external_subtitle")),
      "vod-ptbr-verificados":lambda r:r["kind"] in DAILY_TARGET and r["sub"] and r["responded"],
      "series":lambda r:r["kind"]=="series",
      "canais-series":lambda r:simple_group(r)=="Canais de séries",
      "series-vod":lambda r:r["kind"]=="series",
      "infantil":lambda r:simple_group(r)=="Infantil",
      "internacional":lambda r:False,
      "radios":lambda r:False,
    }
    for r in rows:
        if r["kind"]=="movie" and not r["attrs"].get("tvg-logo"):
            r["movie_card"]=movie_card(r["title"],OUT/"capas")
    counts={}
    for name,test in filters.items():
        selected=[r for r in rows if test(r)]
        write_list(OUT/(name+".m3u"),selected)
        counts[name]=len(selected)
    counts["legendas_externas"]=len(subtitle_records)
    counts["grupos_principais"]=len(set(simple_group(r) for r in rows))
    counts["vod_total"]=sum(r["kind"] in ("movie","series") for r in rows)
    counts["canais_lineares"]=sum(r["kind"]=="live" for r in rows)
    counts["grupos"]={g:sum(simple_group(r)==g for r in rows) for g in MAIN_GROUPS}
    counts["resposta_confirmada_playlist"]=sum(bool(r["responded"]) for r in rows)
    counts["pluto_br"]=sum(r["source"]=="pluto-br" for r in rows)
    counts["runtime_br"]=sum(r["source"]=="runtime-br" for r in rows)
    counts["kenan_kel"]=sum(bool(re.search(r"kenan\s*(?:&|e|and)\s*kel",r["title"],re.I)) for r in rows)
    report={"updated_utc":dt.datetime.now(dt.timezone.utc).isoformat(),
      "counts":counts,"sources":[status for _,status in loaded],"dedup":dedup,"quality_audit":audit,"subtitle_audit":subtitles,"opensubtitles":os_report,"meta_diaria":growth,
      "upstream_checked_entries":sum(r["checked"] for r in rows),
      "note":"Targeted manifest/media response checks are published in canais-monitorados.json; they do not guarantee full playback or availability in Brazil.",
      "epg":EPG,"epg_brasil_alternativo":EPG_BR}
    (OUT/"status.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    checkpoint(report)
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
