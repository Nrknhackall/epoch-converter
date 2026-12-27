import unittest
import json
from decimal import Decimal
from io import StringIO
from unittest.mock import patch

from epoch_converter import epoch_to_iso, iso_to_epoch, main


class EpochTests(unittest.TestCase):
    def test_epoch_zero(self):
        self.assertEqual(epoch_to_iso("0", "seconds"), "1970-01-01T00:00:00Z")

    def test_seconds_with_fraction(self):
        self.assertEqual(epoch_to_iso("1.25", "seconds"), "1970-01-01T00:00:01.250000Z")

    def test_milliseconds(self):
        self.assertEqual(epoch_to_iso("1500", "milliseconds"), "1970-01-01T00:00:01.500000Z")

    def test_negative_epoch(self):
        self.assertEqual(epoch_to_iso("-1", "seconds"), "1969-12-31T23:59:59Z")

    def test_iso_z_to_seconds(self):
        self.assertEqual(iso_to_epoch("1970-01-01T00:00:01Z", "seconds"), 1)

    def test_timezone_offset_normalized_to_epoch(self):
        self.assertEqual(iso_to_epoch("1970-01-01T01:00:00+01:00", "seconds"), 0)

    def test_fractional_epoch_round_trip(self):
        iso = "2024-02-29T12:34:56.123456Z"
        self.assertEqual(epoch_to_iso(str(iso_to_epoch(iso, "seconds")), "seconds"), iso)

    def test_large_epoch_fraction_keeps_microsecond_precision(self):
        iso = "9999-12-31T23:59:59.000001Z"
        epoch = iso_to_epoch(iso, "seconds")
        self.assertEqual(epoch, Decimal("253402300799.000001"))
        self.assertEqual(epoch_to_iso(str(epoch), "seconds"), iso)

    def test_cli_uses_exact_decimal_string_for_fractional_epoch(self):
        output = StringIO()
        with patch("sys.stdout", output):
            self.assertEqual(main(["to-epoch", "9999-12-31T23:59:59.000001Z"]), 0)
        self.assertEqual(json.loads(output.getvalue())["epoch"], "253402300799.000001")

    def test_naive_datetime_rejected(self):
        with self.assertRaisesRegex(ValueError, "timezone"):
            iso_to_epoch("2024-01-01T00:00:00", "seconds")

    def test_finer_than_microsecond_rejected(self):
        with self.assertRaisesRegex(ValueError, "microsecond"):
            epoch_to_iso("0.0000001", "seconds")

    def test_infinite_value_rejected(self):
        with self.assertRaisesRegex(ValueError, "finite"):
            epoch_to_iso("Infinity", "seconds")

    def test_invalid_unit_rejected(self):
        with self.assertRaisesRegex(ValueError, "unit"):
            epoch_to_iso("0", "minutes")

    def test_out_of_range_rejected(self):
        with self.assertRaisesRegex(ValueError, "range"):
            epoch_to_iso("999999999999999999999999", "seconds")


if __name__ == "__main__":
    unittest.main()
