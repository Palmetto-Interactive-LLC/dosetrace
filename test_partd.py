import unittest

from partd import WORK, baseline, dictionary, normalize, resolve


class NameTests(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(normalize("  METFORMIN—HCl.  "), "metformin hcl")
        self.assertEqual(normalize("A / B"), normalize("a-b"))
        self.assertNotEqual(normalize("A / B"), normalize("B / A"))
        self.assertNotEqual(normalize("A / B"), normalize("AB"))
        self.assertNotEqual(normalize("Metformin HCl"), normalize("Metformin"))
        self.assertEqual(normalize("Vitamin B-12"), "vitamin b 12")
        self.assertEqual(normalize(" - "), "")

    def test_baseline(self):
        offers = [
            {"medication_name": name, "brand_generic": kind}
            for name, kind in [
                ("A-B", "Generic"),
                ("A-B", "Generic"),
                ("X", "Generic"),
                ("Y", "Brand"),
            ]
        ]
        pairs = [("Z", "A/B"), ("W", "a b"), ("W", "a b"), ("K", "X HCl")]
        self.assertEqual(
            list(baseline(offers, pairs)),
            [("A-B", "W", "a b"), ("A-B", "Z", "A/B"), ("X", "", "")],
        )

    def test_all_or_nothing(self):
        index = {
            "a": {"2"},
            "b": {"10"},
            "c": {"2", "3"},
            "d": {None},
            "a hcl": {"2"},
            "a hydrochloride": {"3"},
        }
        self.assertEqual(resolve("A/B/A", index), ("10|2", "resolved"))
        self.assertEqual(resolve("A/C", index), ("", "ambiguous"))
        self.assertEqual(resolve("A HCl", index), ("", "ambiguous"))
        self.assertEqual(resolve("A/D", index), ("", "no_base"))
        for name in ["A/unknown", "A/", "A//B", "A/PF", "unknown/A", ""]:
            self.assertEqual(resolve(name, index), ("", "unmatched"))


class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = dictionary(WORK / "rrf")

    def test_precise_ingredient(self):
        for term in ["Metformin HCl", "metformin hydrochloride", "Metformin"]:
            self.assertEqual(resolve(term, self.index), ("6809", "resolved"))
        self.assertEqual(
            resolve("Atorvastatin Calcium", self.index), ("83367", "resolved")
        )

    def test_synonym(self):
        self.assertEqual(resolve("Cholestyramine", self.index), ("2447", "resolved"))

    def test_combination(self):
        self.assertEqual(
            resolve("Amoxicillin/Potassium Clav", self.index), ("48203|723", "resolved")
        )
        self.assertEqual(
            resolve("Lisinopril/HCTZ", self.index), ("29046|5487", "resolved")
        )
        self.assertEqual(
            resolve("Acetaminophen With Codeine", self.index), ("161|2670", "resolved")
        )


if __name__ == "__main__":
    unittest.main()
