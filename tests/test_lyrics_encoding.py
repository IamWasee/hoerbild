"""Unit tests for reading lyrics files in different encodings.

No audio file and no real song text: every lyric below is invented.

Run from the repository root with:
    python -m unittest discover -s tests -v
"""

import codecs
import sys
import tempfile
import types
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Same stubs as in test_lyrics.py: vocals.py imports the audio stack at module
# level, but reading lyrics never touches it.
for _name in ("librosa", "numpy"):
    try:
        __import__(_name)
    except ImportError:
        _stub = types.ModuleType(_name)
        if _name == "numpy":
            _stub.inf = float("inf")
        sys.modules[_name] = _stub

import vocals

LRC = "[00:01.00]schön la la\n[00:02.50]très doré\n"
TEXTS = ["schön la la", "très doré"]


class LyricsEncodingTests(unittest.TestCase):
    def read(self, raw: bytes):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "demo.lrc"
            path.write_bytes(raw)
            return vocals.lade_lyrics(path)

    def assert_lrc(self, raw: bytes, texts=TEXTS):
        lyrics = self.read(raw)
        self.assertEqual(lyrics.format, "lrc")
        self.assertEqual([z.text for z in lyrics.zeilen], texts)

    def test_cp1252_with_even_and_odd_file_size(self):
        raw = LRC.encode("cp1252")
        self.assertNotEqual(len(raw) % 2, len(raw + b"\n") % 2)
        for data in (raw, raw + b"\n"):
            with self.subTest(size=len(data)):
                self.assert_lrc(data)

    def test_example_from_the_issue(self):
        self.assert_lrc(b"[00:01.00]sch\xf6n\n", ["schön"])

    def test_utf8_with_and_without_bom(self):
        self.assert_lrc(LRC.encode("utf-8"))
        self.assert_lrc(LRC.encode("utf-8-sig"))

    def test_utf16_with_bom(self):
        self.assert_lrc(codecs.BOM_UTF16_LE + LRC.encode("utf-16-le"))
        self.assert_lrc(codecs.BOM_UTF16_BE + LRC.encode("utf-16-be"))

    def test_utf16_without_bom(self):
        self.assert_lrc(LRC.encode("utf-16-le"))

    def test_utf16_without_bom_in_a_script_with_few_nul_bytes(self):
        text = "夜の歌を静かに歌う小さな鳥たち"
        self.assert_lrc(f"[00:01.00]{text}\n".encode("utf-16-le"), [text])

    def test_stray_nul_byte_in_utf8(self):
        raw = b"[00:01.00]sch\xc3\xb6n\x00\n"
        self.assertEqual(len(raw) % 2, 0)
        self.assert_lrc(raw, ["schön\x00"])


if __name__ == "__main__":
    unittest.main()
