"""Teste local de dois segundos da fila pessoal. Não grava vídeo nem usa a cota de legendas."""
import concurrent.futures as cf
import datetime as dt
import json
from pathlib import Path
import shutil
import subprocess

from legendas_pessoais import media_parts

def check(row):
    video=row["video"]
    if not media_parts(video):
        return "Fonte fora do escopo"
    cmd=["ffmpeg","-nostdin","-v","error","-rw_timeout","10000000",
         "-protocol_whitelist","https,http,tcp,tls","-i",video,
         "-map","0:v:0","-map","0:a:0","-t","2","-f","framecrc","-"]
    try:
        process=subprocess.run(cmd,capture_output=True,text=True,encoding="utf8",errors="replace",timeout=30)
    except subprocess.TimeoutExpired:
        return "Tempo esgotado"
    streams={line.split(",",1)[0].strip() for line in process.stdout.splitlines() if "," in line and not line.startswith("#")}
    if process.returncode or not {"0","1"}.issubset(streams):
        return "Sem confirmação"
    return "Áudio e vídeo" + (" com aviso" if process.stderr.strip() else "")

def main():
    if not shutil.which("ffmpeg"):
        raise SystemExit("Instale FFmpeg para verificar a seleção.")
    rows=json.loads(Path("public/prioridades-ptbr.json").read_text(encoding="utf8"))
    with cf.ThreadPoolExecutor(max_workers=3) as pool:
        results=list(pool.map(check,rows))
    count=sum(status.startswith("Áudio e vídeo") for status in results)
    lines=["# Verificação local da seleção pessoal","",
           f"Em {dt.datetime.now().astimezone().isoformat(timespec='minutes')}, {count} de {len(rows)} itens produziram quadros de vídeo e amostras de áudio.",
           "O FFmpeg testa os dois primeiros segundos de cada arquivo. A reprodução integral, a legenda e a sincronia precisam de verificação separada.",
           "", "| Tipo | Título da fonte | Resultado |","|---|---|---|"]
    for row,result in zip(rows,results):
        title=" ".join(row["titulo"].split()).replace("|","&#124;")
        kind="Filme" if row["tipo"]=="movie" else "Série"
        lines.append(f"| {kind} | {title} | {result} |")
    Path("TESTE-SELECAO.md").write_text("\n".join(lines)+"\n",encoding="utf8")
    print(lines[2])

if __name__=="__main__":
    main()
