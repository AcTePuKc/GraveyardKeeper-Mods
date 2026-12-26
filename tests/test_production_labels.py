import sys, pathlib, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from build_production_labels import tokens, encode
class ProductionLabelsTests(unittest.TestCase):
    def test_game_markers(self):
        self.assertEqual(tokens('(*) (tavern) (x2) (gld)5 %2 ((en)) (red)'), {'(*)':1,'(tavern)':1,'(x2)':1,'(gld)':1,'%2':1,'((en))':1})
    def test_escaped_and_literal_tab_are_distinct(self):
        self.assertNotEqual(encode(chr(9)), encode(chr(92)+'t'))
    def test_highlight_text_not_a_token(self):
        self.assertEqual(tokens('<Ghost> (faith)5'), tokens('<Призрак> (faith)5'))
