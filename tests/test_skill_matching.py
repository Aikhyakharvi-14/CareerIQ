
import unittest

from src.semantic_matcher import find_exact_skill


class TestSkillMatching(unittest.TestCase):

    def check_match(self, required_skill, resume_text):

        return find_exact_skill(
            required_skill,
            resume_text,
            []
        )

    def test_excel_alias(self):
        self.assertTrue(
            self.check_match("Excel", "I have experience in MS Excel.")
        )

    def test_sql_alias(self):
        self.assertTrue(
            self.check_match("SQL", "Knowledge of Microsoft SQL.")
        )

    def test_power_bi_alias(self):
        self.assertTrue(
            self.check_match("Power BI", "Used Microsoft Power BI.")
        )

    def test_machine_learning_alias(self):
        self.assertTrue(
            self.check_match("Machine Learning", "Experience in ML.")
        )

    def test_aws_alias(self):
        self.assertTrue(
            self.check_match("AWS", "Worked with Amazon Web Services.")
        )

    def test_spark_alias(self):
        self.assertTrue(
            self.check_match("Apache Spark", "Experience with Spark.")
        )

    def test_no_false_java_match(self):
        self.assertFalse(
            self.check_match("Java", "Experience in JavaScript.")
        )

    def test_missing_skill(self):
        self.assertFalse(
            self.check_match("Python", "Experience in Excel and Tableau.")
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
