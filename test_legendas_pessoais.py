import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
import legendas_pessoais as lp

class TestPersonal(unittest.TestCase):
    def test_subtitle(self):
        text="1\n00:00:01,000 --> 00:00:03,000\nOlá!\n\n2\n00:00:04,000 --> 00:00:07,000\nTudo bem?\n"
        self.assertEqual(lp.safe_subtitle(text.encode())[1],7)
        with self.assertRaises(ValueError): lp.safe_subtitle(b"<html>error</html>")
    def test_license(self):
        self.assertTrue(lp.license_ok("https://creativecommons.org/publicdomain/mark/1.0/"))
        self.assertTrue(lp.license_ok("https://creativecommons.org/licenses/by-sa/4.0/"))
        self.assertFalse(lp.license_ok("https://example.org/license"))
    def test_candidate(self):
        r={"tipo":"movie","video":"https://archive.org/download/example/movie.mp4","candidatas":[{"idioma":"pt","file_id":1},{"idioma":"pt-br","file_id":2}]}
        self.assertEqual(lp.candidate(r)["file_id"],2)
    def test_playlist(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"test.srt").write_text("test")
            saved={"abc":{"video":"https://archive.org/download/example/movie.mp4","tipo":"movie","titulo":"Example","file":"test.srt","hash_match":False}}
            lp.export_playlist(root,saved,"#EXTM3U\n")
            data=(root/"playlist-pessoal.m3u").read_text()
            self.assertIn('group-title="Filmes"',data)
            self.assertIn('tvg-name="Example"',data)
            self.assertIn("#EXTVLCOPT:sub-file=",data)
            self.assertIn("conferir sincronia",data)
