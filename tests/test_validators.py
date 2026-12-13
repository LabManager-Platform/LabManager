"""Unit tests for reusable request-input validators."""
import unittest

from scripts.validators import (
    clean_text,
    parse_finite_float,
    parse_optional_finite_float,
    parse_positive_int,
    valid_iso_date,
    valid_reference_range,
)


class InputValidatorTests(unittest.TestCase):
    def test_clean_text_trims_and_enforces_boundaries(self):
        self.assertEqual(clean_text("  sample  ", 6), "sample")
        self.assertIsNone(clean_text("", 10))
        self.assertIsNone(clean_text("x" * 11, 10))
        self.assertIsNone(clean_text("bad\x00value", 20))
        self.assertIsNone(clean_text(None, 10))

    def test_iso_date_validation(self):
        self.assertTrue(valid_iso_date("2026-12-13"))
        self.assertFalse(valid_iso_date("2026-02-30"))
        self.assertFalse(valid_iso_date(""))
        self.assertFalse(valid_iso_date(None))

    def test_positive_integer_rejects_zero_signs_and_non_decimal_values(self):
        self.assertEqual(parse_positive_int("42"), 42)
        self.assertEqual(parse_positive_int(" 7 "), 7)
        for value in ("0", "-1", "+1", "1.0", "1e2", "١٢", "9" * 19, ""):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    parse_positive_int(value)

    def test_finite_float_accepts_valid_numbers(self):
        self.assertEqual(parse_finite_float("1.25"), 1.25)
        self.assertEqual(parse_finite_float("-2e3"), -2000.0)

    def test_finite_float_rejects_nan_infinity_and_invalid_input(self):
        for value in ("nan", "NaN", "inf", "-Infinity", "", "abc", None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    parse_finite_float(value)

    def test_optional_float_distinguishes_empty_from_invalid(self):
        self.assertIsNone(parse_optional_finite_float(""))
        self.assertIsNone(parse_optional_finite_float(None))
        self.assertEqual(parse_optional_finite_float("0"), 0.0)
        with self.assertRaises(ValueError):
            parse_optional_finite_float("NaN")

    def test_reference_range(self):
        self.assertTrue(valid_reference_range(None, None))
        self.assertTrue(valid_reference_range(1.0, None))
        self.assertTrue(valid_reference_range(None, 2.0))
        self.assertTrue(valid_reference_range(1.0, 2.0))
        self.assertTrue(valid_reference_range(2.0, 2.0))
        self.assertFalse(valid_reference_range(3.0, 2.0))


if __name__ == "__main__":
    unittest.main()
