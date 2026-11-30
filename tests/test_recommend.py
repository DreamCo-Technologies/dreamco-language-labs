import unittest
from dreamco_language_labs.recommend import load_languages,recommend_language
class RecommendationTests(unittest.TestCase):
    def test_catalog_is_unique(self):
        rows=load_languages();names=[row["name"] for row in rows]
        self.assertGreaterEqual(len(names),10);self.assertEqual(len(names),len(set(names)))
    def test_cloud_recommendation(self):
        self.assertIn("Go",recommend_language("cloud microservices api"))
    def test_embedded_recommendation(self):
        self.assertIn("C",recommend_language("embedded firmware realtime"))
    def test_invalid_limit(self):
        with self.assertRaises(ValueError):recommend_language("ai",limit=0)
if __name__=="__main__":unittest.main()
