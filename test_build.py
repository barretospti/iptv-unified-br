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
if __name__=="__main__":
    unittest.main()
