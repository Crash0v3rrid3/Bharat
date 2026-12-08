import unittest
from scripts.link_constitution import refs

class CitationTest(unittest.TestCase):
    def test_explicit_mentions_only(self):
        valid={"21":"Constitution/Articles/Article 21","19":"Constitution/Articles/Article 19"}
        result=refs("Article 21 of the Constitution of India; article 19(1) of the Constitution; article 99 of the Constitution; Article 21 of this Act.",valid)
        self.assertEqual(set(result),set(valid.values()))
    def test_plain_section_not_article(self):
        self.assertEqual(refs("section 21 of the Act",{"21":"target"}),{})
