import unittest
import build

SRC=("fixture","https://example.org/list.m3u","br","live",False,"https://example.org/")
class TestBuild(unittest.TestCase):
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
        self.assertEqual([build.group(r) for r in selected],["Séries","Filmes"])
        self.assertTrue(all(r["kind"]=="live" for r in selected))

if __name__=="__main__":
    unittest.main()
