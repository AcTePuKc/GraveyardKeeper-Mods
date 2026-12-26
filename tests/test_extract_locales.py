import struct
import unittest

from tools.extract_locales import parse_locale

def string(s):
    b = s.encode("utf-8")
    return struct.pack("<i", len(b)) + b + b"\0" * ((-len(b)) % 4)

def array(items):
    return struct.pack("<i", len(items)) + b"".join(map(string, items))

def sample(ids, texts, a1=(), a2=()):
    return (b"\0" * 28 + string("lng_en") + string("en") +
            array(ids) + array(texts) + array(a1) + array(a2))

class LocaleParserTests(unittest.TestCase):
    def test_utf8_and_alias(self):
        self.assertEqual(parse_locale(sample(["menu", "empty"], ["Здравей", ""], ["old"], ["menu"])),
                         ("en", ["menu", "empty"], ["Здравей", ""], [("old", "menu")]))
    def test_identical_duplicate_alias_preserved(self):
        self.assertEqual(parse_locale(sample(["k"], ["v"], ["a", "a"], ["k", "k"]))[-1],
                         [("a","k"),("a","k")])
    def test_duplicate_id_rejected(self):
        with self.assertRaises(ValueError):
            parse_locale(sample(["k","k"], ["a","b"]))
    def test_unmatched_array_rejected(self):
        with self.assertRaises(ValueError):
            parse_locale(sample(["k"], []))
    def test_trailing_data_rejected(self):
        with self.assertRaises(ValueError):
            parse_locale(sample(["k"], ["v"]) + b"junk")
    def test_truncated_data_rejected(self):
        with self.assertRaises((ValueError, struct.error)):
            parse_locale(sample(["k"], ["v"])[:-1])

if __name__ == "__main__":
    unittest.main()
