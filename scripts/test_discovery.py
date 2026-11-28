import unittest
from discover_official import allowed,number_candidates,Links
class DiscoveryTests(unittest.TestCase):
    def test_hosts(self):
        self.assertTrue(allowed('https://www.copperascovetx.gov/DocumentCenter'))
        for url in ['http://www.copperascovetx.gov/','https://www.copperascovetx.gov.evil.test/','https://evil.test/','https://user@www.copperascovetx.gov/']:
            self.assertFalse(allowed(url))
    def test_numbers(self):
        self.assertEqual(number_candidates('https://www.copperascovetx.gov/DocumentCenter/View/317/2023-33-Ordering'),['2023-33'])
    def test_links(self):
        p=Links();p.feed('<a href="/DocumentCenter/View/317">PDF</a>')
        self.assertEqual(p.links,['/DocumentCenter/View/317'])
if __name__=='__main__': unittest.main()
