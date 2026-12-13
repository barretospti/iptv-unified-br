"""Local-only playlist and on-demand PT-BR subtitle service.
Requires Python 3. Never expose this service to the public Internet.
"""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import datetime as dt
import getpass
import hashlib
import html
import json
import os
from pathlib import Path
import re
import secrets
import threading
import time
from urllib.parse import urlsplit
import urllib.error
import legendas_pessoais as lp

def item_id(row):
    return hashlib.sha256(row["video"].encode()).hexdigest()

def srt_to_vtt(text):
    text=text.replace("\r\n","\n").replace("\r","\n").lstrip("\ufeff")
    text=re.sub(r"(?m)^(\s*\d{1,2}:\d{2}:\d{2}),(\d{3})(\s+-->\s+\d{1,2}:\d{2}:\d{2}),(\d{3})",r"\1.\2\3.\4",text)
    return "WEBVTT\n\n"+text

class Library:
    def __init__(self, root, key, limit):
        self.root=root
        self.root.mkdir(parents=True,exist_ok=True)
        try: root.chmod(0o700)
        except OSError: pass
        self.key=key
        self.limit=limit
        self.lock=threading.RLock()
        self.media={}
        self.items={}
        self.base="#EXTM3U\n"
        self.refreshed=0
        self.token=os.environ.get("OPENSUBTITLES_TOKEN","").strip()
        self.statefile=root/"estado.json"
        try: self.state=json.loads(self.statefile.read_text(encoding="utf8"))
        except FileNotFoundError: self.state={}
        self.saved=self.state.setdefault("salvas",{})
        self.state.setdefault("access",secrets.token_urlsafe(24))
        self.access=self.state["access"]
        self.save()
    def save(self):
        lp.atom(self.statefile,json.dumps(self.state,ensure_ascii=False,indent=2))
        try: self.statefile.chmod(0o600)
        except OSError: pass
    def refresh(self):
        with self.lock:
            if self.refreshed and time.monotonic()-self.refreshed<900: return
            try:
                items=lp.json_get(lp.RAW+"opensubtitles-ptbr.json")
                base=lp.fetch(lp.RAW+"playlist.m3u",8*1024*1024).decode("utf-8-sig")
                if not base.startswith("#EXTM3U"): raise ValueError("Playlist invalida")
                self.items={item_id(r):r for r in items if lp.candidate(r)}
                self.base=base
                self.refreshed=time.monotonic()
            except (OSError,ValueError,KeyError):
                if not self.refreshed: raise
    def playlist(self, origin, priorities=False):
        self.refresh()
        lines=["#EXTM3U"] if priorities else self.base.rstrip().splitlines()
        urls={line.strip() for line in lines if line.startswith(("http://","https://"))}
        items=self.items
        if priorities:
            queue=lp.json_get(lp.RAW+"prioridades-ptbr.json")
            items={item_id(r):self.items[item_id(r)] for r in queue if item_id(r) in self.items}
        for ident,r in items.items():
            if r["video"] in urls: continue
            group="Filmes" if r["tipo"]=="movie" else "Séries"
            title=lp.clean_title(r["titulo"])
            # These are candidates, not proof of a synchronized subtitle.
            lines.extend(['#EXTINF:-1 group-title="'+group+'" tvg-type="'+r["tipo"]+'",'+title+" [PT-BR sob demanda]",
                "#EXTVLCOPT:sub-file="+origin+"/"+self.access+"/sub/"+ident+".srt",r["video"]])
            urls.add(r["video"])
        return "\n".join(lines)+"\n"
    def subtitle(self, ident):
        with self.lock:
            self.refresh()
            r=self.items.get(ident)
            if not r: raise LookupError("Titulo nao encontrado")
            folder=self.root/"legendas"
            folder.mkdir(exist_ok=True)
            target=folder/(ident+".pt-BR.srt")
            if target.is_file():
                return lp.safe_subtitle(target.read_bytes())[0]
            if not lp.licensed_media(r["video"],self.media):
                raise PermissionError("Licenca de video nao confirmada")
            today=dt.datetime.now(dt.timezone.utc).date().isoformat()
            if self.state.get("data")!=today:
                self.state.update(data=today,tentativas=0,quota_esgotada=False)
            if self.state.get("quota_esgotada") or self.state.get("tentativas",0)>=self.limit:
                raise RuntimeError("Cota de legendas atingida")
            c=lp.candidate(r)
            self.state["tentativas"]=self.state.get("tentativas",0)+1
            self.save()
            try:
                text,last,remaining=lp.os_download(c["file_id"],self.key,self.token)
            except urllib.error.HTTPError as e:
                if e.code==429:
                    self.state["quota_esgotada"]=True
                    self.save()
                raise
            length=lp.duration(r["video"])
            if remaining==0: self.state["quota_esgotada"]=True
            self.save()
            if length and last>length+60: raise ValueError("Legenda ultrapassa a duracao do video")
            lp.atom(target,text)
            self.saved[ident]={"titulo":r["titulo"],"tipo":r["tipo"],"video":r["video"],"file":str(target.relative_to(self.root)),"hash_match":bool(c.get("hash_match")),"duracao_verificada":bool(length),"file_id":c["file_id"]}
            self.save()
            return text

def page(body):
    return '<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>IPTV pessoal</title><style>body{max-width:900px;margin:24px auto;padding:0 16px;background:#151515;color:#eee;font:16px system-ui}a{color:#a9d4ff}li{margin:10px 0}video{width:100%;background:#000}small{color:#bbb}</style>'+body+"</html>"

def handler(lib, port):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def send(self, status, text, typ="text/plain; charset=utf-8"):
            data=text.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type",typ)
            self.send_header("Content-Length",str(len(data)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Referrer-Policy","no-referrer")
            self.end_headers()
            self.wfile.write(data)
        def do_GET(self):
            # Loopback only, no cross-origin access; unguessable path prevents
            # arbitrary websites from triggering quota-consuming downloads.
            if self.headers.get("Host") not in ("127.0.0.1:"+str(port),"localhost:"+str(port)):
                self.send(403,"Host invalido");return
            origin="http://127.0.0.1:"+str(port)
            prefix="/"+lib.access
            path=urlsplit(self.path).path
            if not (path==prefix or path.startswith(prefix+"/")):
                self.send(404,"Nao encontrado");return
            route=path[len(prefix):]
            try:
                if route in ("/playlist.m3u","/prioridades.m3u"):
                    self.send(200,lib.playlist(origin,route=="/prioridades.m3u"),"application/vnd.apple.mpegurl; charset=utf-8");return
                m=re.fullmatch(r"/sub/([0-9a-f]{64})\.(srt|vtt)",route)
                if m:
                    text=lib.subtitle(m[1])
                    self.send(200,srt_to_vtt(text) if m[2]=="vtt" else text,"text/vtt; charset=utf-8" if m[2]=="vtt" else "application/x-subrip; charset=utf-8");return
                lib.refresh()
                m=re.fullmatch(r"/watch/([0-9a-f]{64})",route)
                if m and m[1] in lib.items:
                    r=lib.items[m[1]]
                    # Validate download before showing the video, and use same-origin VTT.
                    lib.subtitle(m[1])
                    body='<p><a href="'+prefix+'/">Voltar</a></p><h2>'+html.escape(r["titulo"])+'</h2><video controls playsinline preload="metadata" src="'+html.escape(r["video"],quote=True)+'"><track kind="subtitles" srclang="pt-BR" label="Português (Brasil)" src="'+prefix+'/sub/'+m[1]+'.vtt" default></video><p>Legenda PT-BR carregada automaticamente. Sincronia ainda pode exigir ajuste.</p>'
                    self.send(200,page(body),"text/html; charset=utf-8");return
                if route in ("","/"):
                    body='<h1>Filmes e séries pessoais</h1><p><a href="'+prefix+'/playlist.m3u">Playlist M3U completa</a></p><p>Escolha um título para carregar a legenda automaticamente. São candidatos; a mídia e a legenda são verificadas durante o acesso.</p>'
                    body+='<p><a href="'+prefix+'/prioridades.m3u">Seleção prioritária M3U</a></p>'
                    for kind,label in (("movie","Filmes"),("series","Séries")):
                        body+="<h2>"+label+"</h2><ul>"
                        body+="".join('<li><a href="'+prefix+'/watch/'+ident+'">'+html.escape(r["titulo"])+'</a></li>' for ident,r in lib.items.items() if r["tipo"]==kind)
                        body+="</ul>"
                    self.send(200,page(body),"text/html; charset=utf-8");return
                self.send(404,"Nao encontrado")
            except PermissionError: self.send(403,"Licenca da midia nao confirmada.")
            except LookupError: self.send(404,"Titulo nao encontrado.")
            except RuntimeError: self.send(429,"Cota de downloads atingida; tente no proximo periodo.")
            except urllib.error.HTTPError as e: self.send(503,"Servico de legenda indisponivel (HTTP "+str(e.code)+").")
            except (OSError,ValueError,KeyError): self.send(503,"Nao foi possivel validar a legenda ou a midia.")
    return Handler

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--port",type=int,default=8765)
    p.add_argument("--root",type=Path,default=Path.home()/".iptv-br-pessoal")
    p.add_argument("--daily-limit",type=int,default=100,choices=range(1,101),metavar="1-100")
    a=p.parse_args()
    key=os.environ.get("OPENSUBTITLES_API_KEY","").strip() or getpass.getpass("Chave OpenSubtitles: ").strip()
    if not key: raise SystemExit("Chave ausente")
    lib=Library(a.root,key,a.daily_limit)
    server=ThreadingHTTPServer(("127.0.0.1",a.port),handler(lib,a.port))
    origin="http://127.0.0.1:"+str(a.port)+"/"+lib.access
    print("Playlist pessoal:",origin+"/playlist.m3u",flush=True)
    print("Player no navegador:",origin+"/",flush=True)
    print("Mantenha o programa aberto; nao compartilhe estes enderecos.",flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: server.server_close()

if __name__=="__main__":
    main()
