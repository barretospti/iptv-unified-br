"""Confere as listas públicas e cada tradução distribuída pelo projeto após o push."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import build

ROOT = Path(__file__).resolve().parent / "public"
BASE = "https://raw.githubusercontent.com/barretospti/iptv-unified-br/main/public/"


def published(name):
    return build.fetch(BASE + name).replace("\r\n", "\n")


def check_track(row):
    path = "legendas-livres/" + row["translation"] + ".pt-BR.srt"
    text = published(path)
    if text != (ROOT / path).read_text(encoding="utf8"):
        raise ValueError("Legenda pública divergente em " + row["title"])
    if not build.sufficient_track(text, row["duration"], row["intertitles"]):
        raise ValueError("Legenda incompleta em " + row["title"])
    return text.count("-->")


def main():
    rows = [r for r in build.commons_catalog() if r.get("translation")]
    for name in ("playlist.m3u", "filmes-vod.m3u", "series-vod.m3u", "verificados.m3u"):
        text = published(name)
        lines = text.splitlines()
        urls = {line for line in lines if line.startswith(("http://", "https://"))}
        print(name, text.count("#EXTINF"), "itens,", sum(r["url"] in urls for r in rows),
              "com tradução do projeto")
        if name in ("playlist.m3u", "filmes-vod.m3u"):
            for r in rows:
                path = "legendas-livres/" + r["translation"] + ".pt-BR.srt"
                label = "descritiva" if r.get("descriptive_ptbr") else "automática" if r.get("automatic_ptbr") else "externa"
                block = (r["title"] + f" [Legenda {label} PT-BR]\n"
                         + "#EXTVLCOPT:sub-file=" + BASE + path + "\n" + r["url"] + "\n")
                if text.count(block) != 1 or lines.count(r["url"]) != 1:
                    raise ValueError(f"{name} sem vínculo único para {r['title']}")
    with ThreadPoolExecutor(4) as pool:
        total = sum(pool.map(check_track, rows))
    print(len(rows), "legendas conferidas,", total, "marcações")


if __name__ == "__main__":
    main()
