import unittest
from dreamco_language_labs import evaluate, load_languages, recommend_language


class InterpreterTests(unittest.TestCase):
    def test_precedence_and_unary(self):
        self.assertEqual(evaluate("2 + 3 * 4"), 14.0)
        self.assertEqual(evaluate("-5 + 2"), -3.0)

    def test_rejects_code_and_boolean_literals(self):
        for expression in ("__import__('os').system('echo unsafe')", "True + 1", "[1,2]"):
            with self.subTest(expression=expression), self.assertRaises(ValueError):
                evaluate(expression)

    def test_rejects_zero_division_nonfinite_and_oversized_values(self):
        for expression in ("1 / 0", "1e999", "9999999999999999 * 9999999999999999"):
            with self.subTest(expression=expression), self.assertRaises(ValueError):
                evaluate(expression)

    def test_rejects_oversized_or_complex_input(self):
        with self.assertRaises(ValueError):
            evaluate("1" * 257)
        with self.assertRaises(ValueError):
            evaluate("+".join(["1"] * 80))


class RecommendationTests(unittest.TestCase):
    def test_catalog_and_recommendations(self):
        rows = load_languages()
        names = [row["name"] for row in rows]
        self.assertGreaterEqual(len(names), 10)
        self.assertEqual(len(names), len(set(names)))
        self.assertIn("Go", recommend_language("cloud microservices api"))
        self.assertIn("C", recommend_language("embedded firmware realtime"))

    def test_invalid_inputs(self):
        for kwargs in ({"use_case": ""}, {"use_case": "ai", "limit": 0},
                       {"use_case": "ai", "limit": True}, {"use_case": "ai", "required_traits": "gpu"}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                recommend_language(**kwargs)


if __name__ == "__main__":
    unittest.main()
