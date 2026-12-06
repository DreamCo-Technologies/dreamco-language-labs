import unittest

from dreamco_language_labs.core import (
    BuddyEnvelope,
    recommend_languages,
    sign_envelope,
    verify_envelope,
)


class LanguageLabsTests(unittest.TestCase):
    def test_task_recommendations_are_domain_scoped(self):
        names = {item["language"] for item in recommend_languages("embedded")}
        self.assertIn("C", names)
        self.assertIn("Rust", names)
        self.assertNotIn("Python", names)

    def test_constraints_can_remove_native_toolchains(self):
        names = {
            item["language"]
            for item in recommend_languages("systems", {"no_native_compiler"})
        }
        self.assertNotIn("C", names)
        self.assertNotIn("C++", names)
        self.assertNotIn("Rust", names)

    def test_unknown_task_returns_no_invented_recommendation(self):
        self.assertEqual(recommend_languages("unknown-domain"), [])

    def test_empty_task_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "task is required"):
            recommend_languages("   ")

    def test_envelope_signature_matches_shared_vector(self):
        envelope = BuddyEnvelope(
            "t1",
            "DreamCo-Technologies/dreamco-language-labs",
            "Recommend a language",
            "2026-12-03T00:00:00Z",
            {},
        )
        signed = sign_envelope(envelope, b"key")
        self.assertEqual(
            signed.signature,
            "b0ec72ac5db7911ba7eab810063f8e568ce2d7596e5ae0226675c949655c7a70",
        )
        self.assertTrue(
            verify_envelope(
                signed, b"key", "DreamCo-Technologies/dreamco-language-labs"
            )
        )
        self.assertFalse(verify_envelope(signed, b"key", "wrong/repo"))

    def test_envelope_rejects_blank_and_oversized_objectives(self):
        blank = BuddyEnvelope(
            "t1", "DreamCo-Technologies/dreamco-language-labs", " ",
            "2026-12-03T00:00:00Z", {},
        )
        oversized = BuddyEnvelope(
            "t1", "DreamCo-Technologies/dreamco-language-labs", "x" * 8001,
            "2026-12-03T00:00:00Z", {},
        )
        self.assertFalse(verify_envelope(sign_envelope(blank, b"key"), b"key", "DreamCo-Technologies/dreamco-language-labs"))
        self.assertFalse(verify_envelope(sign_envelope(oversized, b"key"), b"key", "DreamCo-Technologies/dreamco-language-labs"))


if __name__ == "__main__":
    unittest.main()
