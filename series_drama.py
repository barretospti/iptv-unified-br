"""Gera a seleção linear a partir dos canais que responderam na última rodada."""
from pathlib import Path
import build

ORDER = ("Blue Bloods","The Walking Dead by AMC","CSI: Miami","NCIS","Numbers",
         "Pluto TV Séries Criminais","Pluto TV Séries Drama")

def generate(root=Path("public")):
    catalog=(root/"canais-series.m3u").read_text(encoding="utf8")
    verified=set((root/"verificados.m3u").read_text(encoding="utf8").splitlines())
    src=("pluto-br","https://pluto.tv/br/","br","live",False,"https://pluto.tv/br/")
    found={r["title"]:r for r in build.parse(catalog,src)
           if r["url"] in verified and r["title"] in ORDER}
    if not found:
        raise SystemExit("Verifique a fonte antes de substituir a seleção vazia.")
    lines=[catalog.splitlines()[0]]
    for name in ORDER:
        if name in found:
            r=found[name]
            lines.extend([r["head"]+","+name,*r["extra"],r["url"]])
    (root/"series-crime-drama.m3u").write_text("\n".join(lines)+"\n",encoding="utf8")
    print("Canais selecionados:",len(found))

if __name__=="__main__":
    generate()
