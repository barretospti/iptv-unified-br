"""Personal PT-BR subtitle downloader. Never commit generated media/subtitles."""
import argparse
import datetime as dt
import getpass
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import time
import urllib.error
import urllib.parse as up
import urllib.request as ur

BASE = "https://api.opensubtitles.com/api/v1"
RAW = "https://raw.githubusercontent.com/barretospti/iptv-unified-br/main/public/"
UA = "IPTVUnifiedBR v1.0"
MAX_SUB = 4 * 1024 * 1024
STAMP = re.compile(r"(?m)^\s*(\d{1,2}):(\d{2}):(\d{2})[,.](\d{3})\s+-->\s+(\d{1,2}):(\d{2}):(\d{2})[,.](\d{3})")

def fetch(url, limit, headers=None, data=None, timeout=20):
    req = ur.Request(url, data=data, headers={"User-Agent":UA, **(headers or {})})
    with ur.urlopen(req, timeout=timeout) as r:
        raw = r.read(limit+1)
        if len(raw)>limit:
            raise ValueError("Resposta excede limite")
        return raw

def json_get(url, limit=8*1024*1024):
    return json.loads(fetch(url,limit))

def media_parts(url):
    p=up.urlsplit(url)
    if p.scheme!="https" or p.hostname!="archive.org" or p.query or p.fragment:
        return None
    m=re.fullmatch(r"/download/([^/]+)/(.+\.(?:mp4|m4v|webm|ogv))",up.unquote(p.path),re.I)
    return m.groups() if m else None

def license_ok(value):
    if isinstance(value,list):
        return any(license_ok(x) for x in value)
    if not isinstance(value,str):
        return False
    p=up.urlsplit(value)
    return p.scheme in ("http","https") and p.hostname=="creativecommons.org" and bool(re.fullmatch(r"/(?:publicdomain/(?:mark|zero)/1\.0|licenses/(?:by|by-sa|by-nc|by-nc-sa|by-nd|by-nc-nd)/[1-4]\.0)/?",p.path))

def licensed_media(url, cache):
    parts=media_parts(url)
    if not parts: return False
    ident,filename=parts
    if ident not in cache:
        d=json_get("https://archive.org/metadata/"+up.quote(ident,safe=""))
        cache[ident]=d
    d=cache[ident]
    return license_ok(d.get("metadata",{}).get("licenseurl")) and any(x.get("name")==filename for x in d.get("files",[]) if isinstance(x,dict))

def safe_subtitle(raw):
    if not raw or len(raw)>MAX_SUB: raise ValueError("Legenda vazia ou grande demais")
    for encoding in ("utf-8-sig","cp1252"):
        try:
            text=raw.decode(encoding); break
        except UnicodeError: pass
    else: raise ValueError("Codificacao desconhecida")
    if "\x00" in text: raise ValueError("Arquivo binario")
    matches=list(STAMP.finditer(text))
    if len(matches)<2: raise ValueError("Legenda sem marcacoes suficientes")
    def seconds(nums):
        h,m,s,ms=map(int,nums)
        if m>59 or s>59: raise ValueError("Timestamp invalido")
        return h*3600+m*60+s+ms/1000
    ends=[]
    for m in matches:
        start,end=seconds(m.groups()[:4]),seconds(m.groups()[4:])
        if end<=start: raise ValueError("Timestamp invertido")
        ends.append(end)
    return text.replace("\r\n","\n").replace("\r","\n"),max(ends)

def os_download(file_id,key,token=""):
    if not isinstance(file_id,int) or file_id<=0: raise ValueError("ID invalido")
    headers={"Api-Key":key,"Content-Type":"application/json","Accept":"application/json"}
    if token: headers["Authorization"]="Bearer "+token
    d=json.loads(fetch(BASE+"/download",1024*1024,headers,json.dumps({"file_id":file_id,"sub_format":"srt"}).encode()))
    link=d.get("link","")
    p=up.urlsplit(link)
    if p.scheme!="https" or not p.hostname or not (p.hostname=="opensubtitles.com" or p.hostname.endswith(".opensubtitles.com")):
        raise ValueError("Link de download inesperado")
    # Never forward application credentials to the file URL.
    text,end=safe_subtitle(fetch(link,MAX_SUB))
    return text,end,d.get("remaining")

def duration(url):
    try:
        p=subprocess.run(["ffprobe","-v","error","-rw_timeout","5000000","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",url],capture_output=True,text=True,timeout=25)
        v=float(p.stdout.strip())
        return v if v>0 else None
    except (OSError,ValueError,subprocess.TimeoutExpired):
        return None

def candidate(r):
    if r.get("tipo") not in ("movie","series") or not media_parts(r.get("video","")):
        return None
    items=[x for x in r.get("candidatas",[]) if x.get("idioma")=="pt-br" and isinstance(x.get("file_id"),int) and x["file_id"]>0]
    return max(items,key=lambda x:(bool(x.get("hash_match")),int(x.get("downloads",0) or 0)),default=None)

def atom(path,data):
    tmp=path.with_suffix(path.suffix+".tmp")
    tmp.write_text(data,encoding="utf-8",newline="\n")
    tmp.replace(path)

def clean_title(t):
    return re.sub(r'[\r\n"]+'," ",str(t)).strip()

def vod_extinf(item,label):
    title=clean_title(item["titulo"])
    kind=item["tipo"]
    group="Filmes" if kind=="movie" else "Séries"
    name=f' tvg-name="{title}"' if kind=="movie" else ""
    return f'#EXTINF:-1{name} group-title="{group}" tvg-type="{kind}",{title}{label}'

def export_playlist(root, saved, base):
    lines=base.rstrip().splitlines()
    urls=set(line.strip() for line in lines if line.startswith(("http://","https://")))
    for item in saved.values():
        if item["video"] in urls: continue
        path=root/item["file"]
        if not path.is_file() or not media_parts(item["video"]): continue
        label=" [PT-BR; conferir sincronia]" if not item.get("hash_match") else " [PT-BR]"
        lines.extend([vod_extinf(item,label),
            "#EXTVLCOPT:sub-file="+str(path.resolve()),item["video"]])
        urls.add(item["video"])
    atom(root/"playlist-pessoal.m3u","\n".join(lines)+"\n")

def run(root,key,budget,probe=False):
    root.mkdir(parents=True,exist_ok=True)
    try: root.chmod(0o700)
    except OSError: pass
    subdir=root/"legendas"
    subdir.mkdir(exist_ok=True)
    statefile=root/"estado.json"
    try: state=json.loads(statefile.read_text(encoding="utf-8"))
    except FileNotFoundError: state={}
    saved=state.setdefault("salvas",{})
    today=dt.datetime.now(dt.timezone.utc).date().isoformat()
    if state.get("data")!=today:
        state.update(data=today,tentativas=0)
    budget=max(0,min(budget,100)-state.get("tentativas",0))
    catalog=json_get(RAW+"opensubtitles-ptbr.json")
    base=fetch(RAW+"playlist.m3u",8*1024*1024).decode("utf-8-sig")
    licensed={}
    added=0
    token=os.environ.get("OPENSUBTITLES_TOKEN","").strip()
    queue=[(r,candidate(r)) for r in catalog]
    queue=[(r,c) for r,c in queue if c and hashlib.sha256(r["video"].encode()).hexdigest() not in saved]
    movies=[x for x in queue if x[0]["tipo"]=="movie"]
    series=[x for x in queue if x[0]["tipo"]=="series"]
    queue=[x for i in range(max(len(movies),len(series),0)) for x in movies[i:i+1]+series[i:i+1]]
    for r,c in queue:
        if budget<=0: break
        try:
            if not licensed_media(r["video"],licensed): continue
            # Save the quota debit before the request, including failed downloads.
            state["tentativas"]+=1
            budget-=1
            atom(statefile,json.dumps(state,ensure_ascii=False,indent=2))
            text,last,remaining=os_download(c["file_id"],key,token)
            length=duration(r["video"]) if not probe else None
            if length and last>length+60: raise ValueError("Legenda ultrapassa duracao do video")
            if not probe:
                ident=hashlib.sha256(r["video"].encode()).hexdigest()
                target=subdir/(ident+".pt-BR.srt")
                atom(target,text)
                saved[ident]={"titulo":r["titulo"],"tipo":r["tipo"],"video":r["video"],"file":str(target.relative_to(root)),"hash_match":bool(c.get("hash_match")),"duracao_verificada":bool(length),"file_id":c["file_id"]}
                atom(statefile,json.dumps(state,ensure_ascii=False,indent=2))
            added+=1
            print("PT-BR: arquivo SRT validado; sincronizacao nao comprovada")
            if probe or remaining==0: break
        except ur.HTTPError as e:
            print("HTTP",e.code)
            if e.code in (401,403,406,429): break
        except (ValueError,OSError,KeyError):
            print("Item nao validado")
    if not probe:
        active={r["video"] for r in catalog}
        export_playlist(root,{k:v for k,v in saved.items() if v["tipo"]!="movie" or v["video"] in active},base)
        print("Playlist pessoal:",root/"playlist-pessoal.m3u")
    print("Legendas validadas nesta execucao:",added)
    return added

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--root",type=Path,default=Path.home()/".iptv-br-pessoal")
    p.add_argument("--daily-limit",type=int,default=100,choices=range(1,101),metavar="1-100")
    p.add_argument("--watch",action="store_true",help="repete a cada 6 horas enquanto o programa estiver aberto")
    p.add_argument("--probe",action="store_true",help="teste de um download sem salvar legenda")
    args=p.parse_args()
    key=os.environ.get("OPENSUBTITLES_API_KEY","").strip() or getpass.getpass("Chave OpenSubtitles: ").strip()
    if not key: sys.exit("Chave ausente")
    while True:
        try:
            run(args.root,key,1 if args.probe else args.daily_limit,args.probe)
        except (ValueError,OSError,KeyError):
            print("Falha de rede ou dados; nenhum segredo exibido")
        if not args.watch or args.probe: break
        time.sleep(6*3600)

if __name__=="__main__":
    main()
