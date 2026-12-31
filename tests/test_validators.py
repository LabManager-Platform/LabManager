"""Unit and deterministic property-style tests for input validators."""
import math
import unittest
from datetime import date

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

    def test_clean_text_length_boundaries(self):
        for length in range(1, 129):
            value = "x" * length
            with self.subTest(length=length):
                self.assertEqual(clean_text(value, length), value)
                self.assertIsNone(clean_text(value, length - 1))

    def test_iso_date_validation(self):
        self.assertTrue(valid_iso_date("2026-12-13"))
        self.assertFalse(valid_iso_date("2026-02-30"))
        self.assertFalse(valid_iso_date(""))
        self.assertFalse(valid_iso_date(None))

    def test_iso_date_round_trip_samples(self):
        ordinals = (1, 2, 365, 366, 730120, 1000000, 2000000, 3652059)
        for ordinal in ordinals:
            value = date.fromordinal(ordinal).isoformat()
            with self.subTest(value=value):
                self.assertTrue(valid_iso_date(value))

    def test_iso_date_rejects_invalid_calendar_values(self):
        invalid_dates = (
            "2026-02-29",
            "2025-02-29",
            "2026-04-31",
            "2026-13-01",
            "2026-00-10",
            "2026-1-01",
            "not-a-date",
        )
        for value in invalid_dates:
            with self.subTest(value=value):
                self.assertFalse(valid_iso_date(value))

    def test_positive_integer_rejects_zero_signs_and_non_decimal_values(self):
        self.assertEqual(parse_positive_int("42"), 42)
        self.assertEqual(parse_positive_int(" 7 "), 7)
        for value in ("0", "-1", "+1", "1.0", "1e2", "١٢", "9" * 19, ""):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    parse_positive_int(value)

    def test_positive_integer_round_trip_range(self):
        for number in range(1, 1001):
            with self.subTest(number=number):
                self.assertEqual(parse_positive_int(str(number)), number)
                self.assertEqual(parse_positive_int(f"  {number}  "), number)

    def test_finite_float_accepts_valid_numbers(self):
        self.assertEqual(parse_finite_float("1.25"), 1.25)
        self.assertEqual(parse_finite_float("-2e3"), -2000.0)

    def test_finite_float_rejects_nan_infinity_and_invalid_input(self):
        for value in (
            "nan", "NaN", "inf", "-Infinity", "1e309",
            "9" * 400, "", "abc", None,
        ):
            with self.subTest(value=str(value)[:30]):
                with self.assertRaises(ValueError):
                    parse_finite_float(value)

    def test_finite_float_round_trip_samples(self):
        values = (
            0.0,
            -0.0,
            0.125,
            -0.125,
            1.0,
            -1.0,
            1e-100,
            -1e100,
            1.7976931348623157e308,
        )
        for number in values:
            with self.subTest(number=number):
                parsed = parse_finite_float(repr(number))
                self.assertTrue(math.isfinite(parsed))
                self.assertEqual(parsed, number)

    def test_optional_float_distinguishes_empty_from_invalid(self):
        self.assertIsNone(parse_optional_finite_float(""))
        self.assertIsNone(parse_optional_finite_float("   "))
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

    def test_reference_range_ordering_grid(self):
        values = range(-10, 11)
        for lower in values:
            for upper in values:
                with self.subTest(lower=lower, upper=upper):
                    self.assertEqual(
                        valid_reference_range(lower, upper),
                        lower <= upper,
                    )


if __name__ == "__main__":
    unittest.main()
