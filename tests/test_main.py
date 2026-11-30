import unittest
from main import analyze, parse_cache_control

class CacheProbeTests(unittest.TestCase):
    def test_parses_directives(self):
        self.assertEqual(parse_cache_control('public, max-age=600, stale-while-revalidate=30'),
                         {"public": True, "max-age": "600", "stale-while-revalidate": "30"})

    def test_no_store_finding(self):
        report = analyze({"Cache-Control": "no-store", "ETag": '"abc"'})
        self.assertTrue(any("non-storable" in item for item in report["findings"]))
        self.assertEqual(report["validators"]["ETag"], '"abc"')

if __name__ == "__main__":
    unittest.main()
