import unittest
from dreamco_language_labs.core import BuddyEnvelope, recommend_languages, sign_envelope, verify_envelope
class LanguageLabsTests(unittest.TestCase):
    def test_task_recommendations_are_domain_scoped(self):
        names={x["language"] for x in recommend_languages("embedded")}
        self.assertIn("C",names); self.assertIn("Rust",names); self.assertNotIn("Python",names)
    def test_constraints_can_remove_native_toolchains(self):
        names={x["language"] for x in recommend_languages("systems",{"no_native_compiler"})}
        self.assertNotIn("C",names); self.assertNotIn("C++",names); self.assertNotIn("Rust",names)
    def test_unknown_task_returns_no_invented_recommendation(self):
        self.assertEqual(recommend_languages("unknown-domain"),[])
    def test_envelope_signature_is_bound_to_repo(self):
        env=BuddyEnvelope("t1","DreamCo-Technologies/dreamco-language-labs","Recommend a language","2026-12-03T00:00:00Z",{})
        signed=sign_envelope(env,b"key")
        self.assertTrue(verify_envelope(signed,b"key","DreamCo-Technologies/dreamco-language-labs"))
        self.assertFalse(verify_envelope(signed,b"key","wrong/repo"))
if __name__=="__main__": unittest.main()
