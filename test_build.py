import unittest
import build

SRC=("fixture","https://example.org/list.m3u","br","live",False,"https://example.org/")
class TestBuild(unittest.TestCase):
    def test_retry_deadline(self):
        self.assertEqual(build.retry_deadline(" 123 ",100),223)
        self.assertEqual(build.retry_deadline("Thu, 01 Jan 1970 00:10:00 GMT",100),600)
        self.assertEqual(build.retry_deadline("Thu, 01 Jan 1970 00:00:00 GMT",100),100)
        for invalid in (None,"invalid","-1"):
            self.assertEqual(build.retry_deadline(invalid,100),700)

    def test_commons_throttle_survives_next_audit(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from urllib.error import HTTPError
        rows=list(build.commons_catalog())[:2]
        with TemporaryDirectory() as tmp, patch.object(build,"CACHE",Path(tmp)), \
                patch("time.time",return_value=1000) as clock, \
                patch("urllib.request.urlopen") as request:
            request.side_effect=HTTPError(rows[0]["url"],429,"Limited",{"Retry-After":"720"},None)
            first=build.quality_audit(rows)
            self.assertEqual(first["commons_pausa_segundos"],720)
            self.assertEqual(request.call_count,1)
            clock.return_value=1719
            self.assertEqual(build.quality_audit(rows)["testados_nesta_execucao"],0)
            self.assertEqual(request.call_count,1)
            clock.return_value=1720
            with patch.object(build,"probe",return_value="resposta_midia"), patch("time.sleep"):
                self.assertEqual(build.quality_audit(rows)["responderam"],2)

    def test_rating_refresh_on_push(self):
        import gzip, io, json, os, urllib.error
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        ids = json.loads(Path(build.__file__).with_name("filmes-imdb.json").read_text(encoding="utf8"))
        def data(score):
            return gzip.compress(("tconst\taverageRating\tnumVotes\n" +
                "".join(f"{code}\t{score}\t50\n" for code in set(ids.values()))).encode())
        with TemporaryDirectory() as tmp, patch.object(build, "CACHE", Path(tmp)), \
                patch.dict(os.environ, GITHUB_EVENT_NAME="push"), \
                patch("urllib.request.urlopen") as fetch:
            (Path(tmp)/"imdb-ratings.tsv.gz").write_bytes(data(7.0))
            response = io.BytesIO(data(6.9))
            response.headers = {"ETag": '"revision"'}
            fetch.return_value = response
            self.assertEqual(set(build.movie_ratings().values()), {6.9})
            fetch.side_effect = urllib.error.HTTPError("url", 304, "Not Modified", {}, None)
            self.assertEqual(set(build.movie_ratings().values()), {6.9})
            self.assertEqual(fetch.call_args.args[0].get_header("If-none-match"), '"revision"')

    def test_publication_respects_rating_exclusions(self):
        from verificar_publicacao import eligible_translations
        movie = dict(kind="movie", title="Exemplo (1941)", url="https://example.org/film")
        excluded = {build.vod_title_key(movie): {"motivo": "abaixo_de_7"}}
        self.assertEqual(list(eligible_translations([movie], excluded, set(), "lista")), [])
        self.assertEqual(list(eligible_translations([movie], {}, set(), "lista")), [movie])
        with self.assertRaisesRegex(ValueError, "fora do corte IMDb"):
            list(eligible_translations([movie], excluded, {movie["url"]}, "lista"))

    def test_filter_and_classify(self):
        data='''#EXTM3U
#EXTINF:-1 tvg-id="SFT.br" group-title="Sports",SFT Combat
https://example.org/sft.m3u8
#EXTINF:-1,Premiere 2 HD
https://example.org/premiere.m3u8
#EXTINF:-1,Pluto TV
https://pluto.tv/stream.m3u8
#EXTINF:-1,Canal GOAT
https://example.org/goat.m3u8
#EXTINF:-1,NetMovies
https://example.org/netmovies.m3u8
'''
        rows=list(build.parse(data,SRC))
        self.assertEqual(len(rows),3)
        self.assertEqual([build.category(r) for r in rows],["Esportes - Lutas","Esportes - Futebol","Cinema ao vivo"])
        self.assertTrue(all(r["br"] for r in rows))
        self.assertEqual(len(build.merge(rows+rows)),3)
    def test_no_hls_manifest_as_list(self):
        with self.assertRaises(ValueError):
            list(build.parse("#EXTM3U\n#EXT-X-TARGETDURATION:6\n",SRC))
    def test_scope_and_groups(self):
        data='''#EXTM3U
#EXTINF:-1 tvg-id="Sport.br@HD" group-title="Sports",Sport HD
https://example.org/sport-hd.m3u8
#EXTINF:-1 tvg-id="Sport.br@SD" group-title="Sports",Sport SD
https://example.org/sport-sd.m3u8
#EXTINF:-1 tvg-id="News.pt",News Portugal
https://example.org/news.m3u8
#EXTINF:-1 tvg-id="Naruto.us@BR",Naruto Brazil
https://jmp2.uk/plu-1234.m3u8
'''
        rows=list(build.parse(data,SRC))
        self.assertEqual(len(rows),3)
        selected=[r for r in build.merge(rows) if build.selected_for_brazil(r)]
        self.assertEqual(len(selected),1)
        self.assertEqual(build.group(selected[0]),"Esportes")
    def test_vod_language(self):
        src=("fixture","https://example.org/list.m3u","world","movie",False,"https://example.org/")
        data='''#EXTM3U
#EXTINF:-1 audio-language="por",Filme A
https://example.org/a.mp4
#EXTINF:-1 subtitle-language="pt-BR",Filme B
https://example.org/b.mp4
#EXTINF:-1,Filme C
https://example.org/c.mp4
'''
        rows=list(build.parse(data,src))
        self.assertEqual([build.selected_for_brazil(r) for r in rows],[True,True,False])
        self.assertEqual(build.group(rows[0]),"Filmes")
    def test_no_episode_collapse(self):
        src=("fixture","https://example.org/list.m3u","world","series",False,"https://example.org/")
        data='''#EXTM3U
#EXTINF:-1 tvg-id="show" audio-language="por",Serie S01E01
https://example.org/1.mp4
#EXTINF:-1 tvg-id="show" audio-language="por",Serie S01E02
https://example.org/2.mp4
'''
        self.assertEqual(len(build.merge(list(build.parse(data,src)))),2)

    def test_pluto_br_series_and_scope(self):
        src=("pluto-br","https://example.org/list.m3u","br","live",False,"https://example.org/")
        data='''#EXTM3U
#EXTINF:-1 tvg-id="kenan" group-title="Nickelodeon",Kenan & Kel
https://example.org/kenan.m3u8
#EXTINF:-1 tvg-id="pluto-film" group-title="Filmes",Pluto TV Cine
https://example.org/filme.m3u8
#EXTINF:-1 group-title="Noticias",CBS News 24/7
https://example.org/news.m3u8
'''
        rows=list(build.parse(data,src))
        selected=[r for r in rows if build.eligible(r) and build.selected_for_brazil(r)]
        self.assertEqual([build.group(r) for r in selected],["Canais de séries","Canais de filmes"])
        self.assertTrue(all(r["kind"]=="live" for r in selected))

    def test_prefers_responding_alternative(self):
        data='''#EXTM3U
#EXTINF:-1 tvg-id="Canal.br" group-title="Sports",Canal HD
https://example.org/hd.m3u8
#EXTINF:-1 tvg-id="Canal.br" group-title="Sports",Canal SD
https://example.org/sd.m3u8
'''
        rows=list(build.parse(data,SRC))
        rows[0].update(quality=1080,responded=False,checked_response=True)
        rows[1].update(quality=480,responded=True,checked_response=True)
        self.assertEqual(build.merge(rows)[0]["url"],"https://example.org/sd.m3u8")
    def test_licensed_vod_discovery(self):
        lic={"url":"https://creativecommons.org/licenses/by/4.0/"}
        data={"movies":[{"id":"ok","title":"Filme","language":"por","license":lic,"url":"https://archive.org/download/ok/a.mp4"},{"id":"no","title":"Sem licença","url":"https://archive.org/download/no/b.mp4"},{"id":"other","title":"Fora da fonte","license":lic,"url":"https://example.org/c.mp4"}]}
        rows=build.nexus_vod_rows(data)
        self.assertEqual(len(rows),1)
        self.assertTrue(build.selected_for_brazil(rows[0]))
    def test_commons_curated(self):
        rows=build.commons_rows()
        self.assertEqual(len(rows),7)
        self.assertTrue(all(build.selected_for_brazil(r) for r in rows))

    def test_runtime_region_and_groups(self):
        src=("runtime-br","https://example.org/list.m3u","br","live",False,"https://example.org/")
        data='''#EXTM3U
#EXTINF:-1 tvg-id="4676" tvg-name="4676",Runtime Ação
https://example.org/action.m3u8
#EXTINF:-1 tvg-id="6582",Runtime Series
https://example.org/series.m3u8
#EXTINF:-1 tvg-id="3270",Runtime Español
https://example.org/es.m3u8
#EXTINF:-1 tvg-id="3485",Runtime
https://example.org/en.m3u8
'''
        rows=[r for r in build.parse(data,src) if build.selected_for_brazil(r)]
        self.assertEqual([build.group(r) for r in rows],["Canais de filmes","Canais de séries"])
        self.assertEqual(build.label_key(rows[0]),"runtime acao")

    def test_external_subtitle_match(self):
        meta={"files":[{"name":"Episode.S01E01.pt-br.srt"},{"name":"Episode.S01E01.pt.vtt"},{"name":"Episode.S01E02.pt-br.srt"},{"name":"Episode.S01E01.es.srt"}]}
        tracks=build.archive_subtitle_candidates("https://archive.org/download/show/Episode.S01E01.mp4",meta)
        self.assertEqual([t["language"] for t in tracks],["pt-br"])
        self.assertIn("S01E01.pt-br.srt",tracks[0]["url"])
    def test_subtitle_text_validation(self):
        self.assertTrue(build.subtitle_format_ok("1\n00:00:01,000 --> 00:00:03,000\nTeste\n"))
        self.assertTrue(build.subtitle_format_ok("WEBVTT\n\n00:00:01.000 --> 00:00:03.000\nTeste"))
        self.assertFalse(build.subtitle_format_ok("<html>Error</html>"))
    def test_international_subtitle_candidates(self):
        rows=build.international_commons_rows()
        self.assertEqual(len(rows),3)
        self.assertTrue(all(r.get("subtitle_candidate") for r in rows))
        self.assertTrue(all(not build.selected_for_brazil(r) for r in rows))

    def test_os_movie_exact_year_and_language(self):
        q=build.os_query({"title":"Example Film (1930)","kind":"movie"})
        self.assertEqual(q["languages"],"pt-br")
        def entry(lang,year):
            return {"attributes":{"language":lang,"feature_details":{"feature_type":"Movie","title":"Example Film","year":year},"files":[{"file_id":123}],"download_count":10}}
        hits=build.os_matches(q,{"data":[entry("pt",1930),entry("pt-br",1931),entry("pt-br",1930)]})
        self.assertEqual(len(hits),1)
        self.assertEqual(hits[0]["file_id"],123)
    def test_os_episode_exact(self):
        q=build.os_query({"title":"Example Show - S01E02 Episode name","kind":"series"})
        self.assertEqual(q["query"],"Example Show")
        self.assertEqual(q["episode_number"],2)
        def entry(ep):
            return {"attributes":{"language":"pt-br","feature_details":{"feature_type":"Episode","parent_title":"Example Show","season_number":1,"episode_number":ep},"files":[{"file_id":ep}]}}
        self.assertEqual([x["file_id"] for x in build.os_matches(q,{"data":[entry(1),entry(2)]})],[2])
    def test_ptbr_only_subtitle(self):
        src=("fixture","https://example.org/list.m3u","world","movie",False,"https://example.org/")
        rows=list(build.parse('#EXTM3U\n#EXTINF:-1 subtitle-language="pt",Filme\nhttps://example.org/f.mp4\n#EXTINF:-1 subtitle-language="pt-BR",Filme 2\nhttps://example.org/g.mp4\n',src))
        self.assertEqual([build.selected_for_brazil(r) for r in rows],[False,True])

    def test_balanced_daily_search(self):
        movies=[("m"+str(i),{"type":"movie","query":"Film "+str(i)}) for i in range(100)]
        episodes=[("e"+str(i),{"type":"episode","query":"Show "+str(i//3)}) for i in range(90)]
        selected=build.balanced_queue(movies+episodes,20)
        self.assertEqual(len(selected),20)
        self.assertEqual(sum(q["type"]=="movie" for _,q in selected),16)
        self.assertEqual(len({q["query"] for _,q in selected if q["type"]=="episode"}),4)
        self.assertEqual(selected[:5],movies[:4]+episodes[:1])
        self.assertEqual(build.balanced_queue(movies,80),movies[:80])
        self.assertEqual(len(build.balanced_queue(movies[:2]+episodes,80)),80)
        self.assertEqual(len(build.balanced_queue(movies[:2]+episodes[:1])),3)
    def test_three_curation_groups(self):
        films=[("f"+str(i),dict(type="movie",query="Film")) for i in range(80)]
        shows=[("s"+str(i),dict(type="episode",query="Ozark")) for i in range(80)]
        minis=[("n"+str(i),dict(type="episode",query="Episode",_parent_title="Objetos Cortantes")) for i in range(80)]
        minis.append(("n80",dict(type="episode",query="Sisters and Secrets")))
        selected=build.balanced_queue(minis+shows+films)
        self.assertEqual([sum(k.startswith(g) for k,_ in selected) for g in "fsn"],[56,16,8])
        self.assertEqual([k for k,_ in selected if k.startswith("n")][:2],["n0","n80"])
        self.assertEqual(len(set(k for k,_ in selected)),80)
        self.assertEqual(len(build.balanced_queue(minis)),80)
        regular,short=build.curation_targets()
        self.assertFalse(build.target_aliases(regular).keys() & build.target_aliases(short).keys())

    def test_growth_requires_target_and_episode(self):
        targets=build.series_targets()
        for name in ("The Wire","A Escuta"):
            self.assertEqual(build.growth_key(dict(kind="series",title=name+" S01E01"),targets),"series:the wire")
        for name in ("Brasil Hoje S01E01","ESOcast S01E01","Cute Dudes S01E01","The Wire"):
            self.assertIsNone(build.growth_key(dict(kind="series",title=name),targets))
        self.assertEqual(build.growth_key(dict(kind="movie",title="Limite (1931)"),targets),"movie:limite:1931")

    def test_daily_title_identity(self):
        a={"kind":"series","title":"Example Show - S01E01 First"}
        b={"kind":"series","title":"Example Show - S02E03 Other"}
        self.assertEqual(build.vod_title_key(a),build.vod_title_key(b))
        self.assertIsNone(build.vod_title_key({"kind":"live","title":"Example Show"}))
        self.assertNotEqual(build.vod_title_key({"kind":"movie","title":"Example Film (1930)"}),build.vod_title_key({"kind":"movie","title":"Example Film (1940)"}))

    def test_movie_cutoff(self):
        row=dict(kind="movie",title="Example (1990)")
        review={}
        for score in (7.0,7.1,6.9):
            self.assertEqual(build.movie_filter(row,{"movie:example:1990":score},review),score>=7)
        self.assertEqual(review["movie:example:1990"]["motivo"],"abaixo_de_7")
        self.assertFalse(build.movie_filter(row,{},review))
        self.assertEqual(review["movie:example:1990"]["motivo"],"sem_nota_confirmada")
        for kind in ("live","series"):
            self.assertTrue(build.movie_filter(dict(kind=kind),{},review))

    def test_curated_queries(self):
        for title in ("Detour (1945) [HD] (1945)","Detour - 1945","Detour (1945) - restored"):
            self.assertEqual(build.os_query(dict(title=title,kind="movie"))["query"],"Detour")
        self.assertEqual(build.series_name("Bonanza public domain episodes"),"Bonanza")
        self.assertEqual(build.series_name("Taxi Season 1"),"Taxi")
        self.assertEqual(build.series_name("The Lone Ranger TV Show"),"The Lone Ranger")

    def test_open_translations(self):
        rows=[r for r in build.commons_catalog() if r.get("translation")]
        self.assertTrue({"sintel","notre-dame","caligari"}<={r["translation"] for r in rows})
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from unittest.mock import patch
        with TemporaryDirectory() as folder,patch.object(build,"CACHE",Path(folder)):
            self.assertEqual(build.commons_tracks(rows),len(rows))
        for row in rows:
            self.assertTrue(build.selected_for_brazil(row))
            self.assertTrue(row["external_subtitle"]["url"].endswith(row["translation"]+".pt-BR.srt"))
            self.assertIn("#EXTVLCOPT:sub-file="+row["external_subtitle"]["url"],row["extra"])

    def test_automatic_subtitle_timeline(self):
        from pathlib import Path
        from legendas_pessoais import STAMP
        folder=Path(__file__).parent/"public"/"legendas-livres"
        for row in build.commons_catalog():
            if not (row.get("automatic_ptbr") or row.get("descriptive_ptbr")): continue
            with self.subTest(title=row["title"]):
                track=(folder/(row["translation"]+".pt-BR.srt")).read_text(encoding="utf8")
                starts=[tuple(map(int,m.groups()[:4])) for m in STAMP.finditer(track)]
                self.assertEqual(len(starts),track.count("-->"))
                self.assertEqual(starts,sorted(set(starts)))

    def test_movie_name_and_card(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        row=next(r for r in build.commons_catalog() if r["kind"]=="movie")
        row["title"]="Ação, Câmera (1946)"
        row["head"]+=' tvg-name="123"'
        with TemporaryDirectory() as folder:
            path=Path(folder)/"test.m3u"
            row["movie_card"]=build.movie_card(row["title"],path.parent)
            build.write_list(path,[row])
            info=path.read_text(encoding="utf8").splitlines()[1]
            self.assertEqual(info.count("tvg-name="),1)
            self.assertIn('tvg-name="Ação, Câmera (1946)"',info)
            self.assertIn('tvg-logo="'+row["movie_card"]+'"',info)
            self.assertTrue((path.parent/row["movie_card"].split("/")[-1]).is_file())
            self.assertTrue(info.endswith(","+row["title"]))

    def test_automatic_subtitle_label(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        rows=[r for r in build.commons_catalog() if r.get("translation")]
        with TemporaryDirectory() as folder:
            build.commons_tracks(rows)
            path=Path(folder)/"test.m3u"
            build.write_list(path,rows)
            titles=[s for s in path.read_text(encoding="utf8").splitlines() if s.startswith("#EXTINF")]
            self.assertEqual(len(rows),len(titles))
            self.assertTrue(any(r["automatic_ptbr"] for r in rows))
            for row,title in zip(rows,titles):
                label="descritiva" if row.get("descriptive_ptbr") else "automática" if row["automatic_ptbr"] else "externa"
                self.assertTrue(title.endswith(f" [Legenda {label} PT-BR]"))

    def test_silent_film_intertitles(self):
        track="".join(f"{n}\n00:{minute:02d}:00,000 --> 00:{minute:02d}:02,000\nLetreiro\n\n"
                      for n,minute in enumerate(range(1,20,2),1))
        self.assertFalse(build.sufficient_track(track,1200))
        self.assertTrue(build.sufficient_track(track,1200,True))
        self.assertFalse(build.sufficient_track(track,2100,True))
        self.assertFalse(build.sufficient_track(track.replace("00:19:", "00:17:"),1200,True))

    def test_curated_commons(self):
        rows=list(build.commons_catalog())
        self.assertEqual(len(rows),len({r["url"] for r in rows}))
        self.assertTrue(all(r["attrs"]["license"] and r["attrs"]["author"] for r in rows))
        self.assertTrue(all(not build.selected_for_brazil(r) for r in rows))
        series=[r for r in rows if r["kind"]=="series"]
        self.assertEqual(len({build.vod_title_key(r) for r in series}),14)
        previous={build.vod_title_key(series[0])}
        queue=build.commons_queue(series,lambda r:0,previous)
        self.assertEqual(len(previous|{build.vod_title_key(r) for r in queue[:13]}),14)
        srt="1\n00:00:01,000 --> 00:00:02,000\nOlá\n\n2\n00:01:00,000 --> 00:01:10,000\nFim\n"
        self.assertTrue(build.sufficient_track(srt,80))
        self.assertFalse(build.sufficient_track(srt,6000))
        self.assertFalse(build.sufficient_track(srt,20))

    def test_shortlist(self):
        rows=[]
        sources={}
        for i,t in enumerate(["Example (1930)","Detour (1945)","Detour (1945)","Vampyr (1932)","Taxi Season 1 S01E01","Taxi Season 2 S02E01"]):
            kind="series" if i>=4 else "movie"
            sources[i]=dict(title=t,kind=kind)
            rows.append(dict(video=i,titulo=t,tipo=kind,candidatas=[dict(downloads=i)]))
        chosen,counts=build.shortlist(rows,sources,{0,1,2,4,5})
        self.assertEqual(counts,dict(movie=2,series=1))
        self.assertEqual(chosen[0]["video"],2)
        self.assertNotIn(3,[x["video"] for x in chosen])

    def test_episode_missing_season(self):
        q=build.os_query({"title":"Example Show - Episódio 7 - The Long Road","kind":"series","url":"https://archive.org/download/show/road.mp4"})
        self.assertEqual(q["_parent_title"],"Example Show")
        self.assertNotIn("season_number",q)
        def entry(show,title):
            return {"attributes":{"language":"pt-br","feature_details":{"feature_type":"Episode","parent_title":show,"title":title,"season_number":2,"episode_number":3},"files":[{"file_id":1}]}}
        hits=build.os_matches(q,{"data":[entry("Other Show","The Long Road"),entry("Example Show","Different"),entry("Example Show","The Long Road")]})
        self.assertEqual(len(hits),1)
        self.assertEqual(hits[0]["temporada"],2)
        self.assertEqual(hits[0]["episodio"],3)
        self.assertIsNone(build.os_query({"kind":"series","title":"Example Show - Episódio 7 - Episode 7"}))
    def test_episode_explicit_filename(self):
        q=build.os_query({"title":"Example Show - Episódio 7 - Road","kind":"series","url":"https://archive.org/download/show/Example.Show.S02E03.mp4"})
        self.assertEqual((q["season_number"],q["episode_number"]),(2,3))

    def test_episode_naming_variants(self):
        for name in ("Example Show S01E01","Example Show s1e1","Example Show S01.E01","Example Show 1x01","Example Show T01 EP01","Example Show Season 1 Episode 1"):
            with self.subTest(name=name):
                q=build.os_query({"kind":"series","title":name})
                self.assertEqual((q["query"],q["season_number"],q["episode_number"]),("Example Show",1,1))
        self.assertIsNone(build.episode_code("Example Show S01E01E02"))
        self.assertIsNone(build.episode_code("Example Show S01E01-E03"))
    def test_episode_structured_metadata(self):
        q=build.os_query({"kind":"series","title":"Episode name","attrs":{"series-title":"Example Show","episode-title":"Episode name","season-number":"2","episode-number":"4"}})
        self.assertEqual((q["query"],q["season_number"],q["episode_number"]),("Example Show",2,4))
        self.assertEqual(len(list(build.os_search_variants(q))),3)
    def test_episode_metadata_without_season(self):
        q=build.os_query({"kind":"series","title":"Archive title","attrs":{"series-title":"Example Show","episode-title":"Long Road"}})
        self.assertEqual(q["_parent_title"],"Example Show")
        self.assertNotIn("season_number",q)
        self.assertEqual(len(list(build.os_search_variants(q))),2)

    def test_linear_and_vod_groups_are_separate(self):
        for kind,expected in (("movie","Filmes"),("series","Séries")):
            src=("fixture","https://example.org/list.m3u","world",kind,False,"https://example.org/")
            rows=list(build.parse('#EXTM3U\n#EXTINF:-1 audio-language="pt-BR",Example Title\nhttps://example.org/video.mp4\n',src))
            self.assertEqual(build.group(rows[0]),expected)
        self.assertEqual(len(build.MAIN_GROUPS),7)

if __name__=="__main__":
    unittest.main()
