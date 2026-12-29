import unittest

from nova_vision.analyzer import StudyInputs, analyze


class AnalyzerTests(unittest.TestCase):
    def test_concave_is_bullish_example(self):
        result = analyze(StudyInputs(blow_zone_shape="Concave"))
        self.assertEqual(result["label"], "BULLISH PATTERN EXAMPLE")

    def test_convex_is_bearish_example(self):
        result = analyze(StudyInputs(blow_zone_shape="Convex"))
        self.assertEqual(result["label"], "BEARISH PATTERN EXAMPLE")

    def test_conflicting_observations_are_mixed(self):
        result = analyze(StudyInputs(
            blow_zone_shape="Concave",
            level="Resistance",
            reaction="Downward bounce observed",
        ))
        self.assertEqual(result["label"], "MIXED EVIDENCE")

    def test_no_observations_are_insufficient(self):
        result = analyze(StudyInputs())
        self.assertEqual(result["label"], "INSUFFICIENT EVIDENCE")


if __name__ == "__main__":
    unittest.main()
