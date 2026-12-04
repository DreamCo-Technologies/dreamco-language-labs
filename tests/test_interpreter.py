import unittest
from dreamco_language_labs.interpreter import evaluate
class InterpreterTests(unittest.TestCase):
 def test_precedence(self):self.assertEqual(evaluate("2 + 3 * 4"),14.0)
 def test_unary(self):self.assertEqual(evaluate("-5 + 2"),-3.0)
 def test_rejects_code(self):
  with self.assertRaises(ValueError):evaluate("__import__('os').system('echo unsafe')")
 def test_zero_division(self):
  with self.assertRaises(ValueError):evaluate("1 / 0")
if __name__=="__main__":unittest.main()
