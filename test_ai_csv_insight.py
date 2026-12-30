import unittest

from ai_csv_insight import infer_type, profile_csv, render_report

SAMPLE = """name,age,city,joined,score
Ali,24,Lahore,2026-01-05,88.5
Sara,31,Karachi,2026-02-11,92.0
Ali,24,Lahore,2026-01-05,88.5
Bilal,,Islamabad,2026-03-01,
"""


class TestInferType(unittest.TestCase):
    def test_integer(self):
        self.assertEqual(infer_type(["1", "2", "3"]), "integer")

    def test_number(self):
        self.assertEqual(infer_type(["1.5", "2"]), "number")

    def test_date(self):
        self.assertEqual(infer_type(["2026-01-05", "2026-02-11"]), "date")

    def test_boolean(self):
        self.assertEqual(infer_type(["true", "False"]), "boolean")

    def test_text(self):
        self.assertEqual(infer_type(["Lahore", "Karachi"]), "text")

    def test_empty(self):
        self.assertEqual(infer_type([]), "empty")

    def test_leading_zero_ids_are_identifiers(self):
        # '007' and '7' can be two different products — never merge them.
        self.assertEqual(infer_type(["007", "7"]), "identifier")

    def test_plain_integers_stay_integer(self):
        self.assertEqual(infer_type(["7", "42", "0"]), "integer")


class TestProfileCsv(unittest.TestCase):
    def setUp(self):
        self.profile = profile_csv(SAMPLE)

    def test_shape(self):
        self.assertEqual(self.profile.rows, 4)
        self.assertEqual(self.profile.columns, 5)

    def test_duplicate_rows(self):
        self.assertEqual(self.profile.duplicate_rows, 1)

    def test_missing_values(self):
        age = next(p for p in self.profile.column_profiles if p.name == "age")
        self.assertEqual(age.missing, 1)
        self.assertEqual(age.inferred_type, "integer")

    def test_numeric_stats(self):
        score = next(p for p in self.profile.column_profiles if p.name == "score")
        self.assertEqual(score.minimum, 88.5)
        self.assertEqual(score.maximum, 92.0)

    def test_date_range(self):
        joined = next(p for p in self.profile.column_profiles if p.name == "joined")
        self.assertEqual(joined.earliest, "2026-01-05")
        self.assertEqual(joined.latest, "2026-03-01")

    def test_warnings_mention_duplicates(self):
        self.assertTrue(any("duplicate" in w for w in self.profile.warnings))

    def test_report_renders(self):
        report = render_report(self.profile)
        self.assertIn("AI CSV Insight", report)
        self.assertIn("Rows: 4", report)

    def test_leading_zero_warning_and_distinct_values(self):
        profile = profile_csv("part_id,qty\n007,3\n7,5\n")
        part = next(p for p in profile.column_profiles if p.name == "part_id")
        self.assertEqual(part.inferred_type, "identifier")
        self.assertEqual(part.unique, 2)
        self.assertEqual(part.leading_zero_values, 1)
        self.assertTrue(any("leading-zero" in w for w in profile.warnings))

    def test_semicolon_delimiter(self):
        profile = profile_csv("a;b\n1;2\n3;4\n")
        self.assertEqual(profile.columns, 2)
        self.assertEqual(profile.rows, 2)


if __name__ == "__main__":
    unittest.main()
