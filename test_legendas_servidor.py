import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
import legendas_servidor as ls

SRT="1\n00:00:01,000 --> 00:00:03,000\nOlá\n\n2\n00:00:04,000 --> 00:00:07,000\nTudo bem?\n"
ROW={"titulo":"Example Movie (1930)","tipo":"movie","video":"https://archive.org/download/example/example.mp4","candidatas":[{"idioma":"pt-br","file_id":12,"downloads":1}]}
class TestLocalServer(unittest.TestCase):
    def test_vtt(self):
        self.assertEqual(ls.lp.safe_subtitle(SRT.replace("\n","\r\n").encode())[0],SRT)
        self.assertTrue(ls.srt_to_vtt(SRT).startswith("WEBVTT"))
        self.assertIn("00:00:01.000 --> 00:00:03.000",ls.srt_to_vtt(SRT))
    def test_download_once_and_quota(self):
        with TemporaryDirectory() as d:
            lib=ls.Library(Path(d),"test",1)
            with patch.object(ls.lp,"json_get",return_value=[ROW]),patch.object(ls.lp,"fetch",return_value=b"#EXTM3U\n"),patch.object(ls.lp,"licensed_media",return_value=True),patch.object(ls.lp,"duration",return_value=100),patch.object(ls.lp,"os_download",return_value=(SRT,7,0)) as download:
                playlist=lib.playlist("http://127.0.0.1:8765")
                self.assertIn('group-title="Filmes"',playlist)
                self.assertIn('tvg-name="Example Movie (1930)"',playlist)
                self.assertIn("#EXTVLCOPT:sub-file=",playlist)
                self.assertEqual(lib.playlist("http://127.0.0.1:8765",True).count("#EXTINF:"),1)
                ident=ls.item_id(ROW)
                self.assertEqual(lib.subtitle(ident),SRT)
                self.assertEqual(lib.subtitle(ident),SRT)
                download.assert_called_once()
                self.assertEqual(lib.state["tentativas"],1)
    def test_denied_license(self):
        with TemporaryDirectory() as d:
            lib=ls.Library(Path(d),"test",1)
            with patch.object(ls.lp,"json_get",return_value=[ROW]),patch.object(ls.lp,"fetch",return_value=b"#EXTM3U\n"),patch.object(ls.lp,"licensed_media",return_value=False),patch.object(ls.lp,"os_download") as download:
                with self.assertRaises(PermissionError): lib.subtitle(ls.item_id(ROW))
                download.assert_not_called()
