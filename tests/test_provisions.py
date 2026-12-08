import unittest
from scripts.provisions import provisions
class ProvisionTest(unittest.TestCase):
    def test_toc_and_body(self):
        text="1. Short title.\n2. Definitions.\n1. Short title.—This Act applies.\n2. Definitions.—See section 1 of this Act."
        self.assertEqual([x[0] for x in provisions(text)],["1","2"])
    def test_duplicate_boundaries_skipped(self):
        self.assertEqual(provisions("1. Title.—First\n1. Title.—Second"),[])
