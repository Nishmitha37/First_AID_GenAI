import unittest
from severity_classifier import classify_severity

class TestSeverityClassifier(unittest.TestCase):
    def test_small_burn(self):
        self.assertEqual(classify_severity("I have a small burn on my forearm.")["severity"],"mild")
    def test_minor_cut(self):
        self.assertEqual(classify_severity("I have a small cut and minor bleeding.")["severity"],"mild")
    def test_fainting(self):
        self.assertEqual(classify_severity("Someone fainted but is now breathing normally.")["severity"],"moderate")
    def test_heavy_bleeding(self):
        self.assertEqual(classify_severity("There is heavy bleeding from a deep cut.")["severity"],"severe")
    def test_breathing(self):
        self.assertEqual(classify_severity("The person has difficulty breathing.")["severity"],"severe")
    def test_unconscious(self):
        self.assertEqual(classify_severity("The person is unconscious and not breathing normally.")["severity"],"severe")
    def test_severe_overrides_mild(self):
        self.assertEqual(classify_severity("small burn but also difficulty breathing")["severity"],"severe")
    def test_empty(self):
        self.assertEqual(classify_severity("")["severity"],"mild")

if __name__=="__main__":
    unittest.main(verbosity=2)
