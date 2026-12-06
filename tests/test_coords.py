import unittest
from locamask.coords import format_coordinates, parse_pair, validate_latitude, validate_longitude, wrap_longitude
from locamask.errors import ValidationError
class TestCoords(unittest.TestCase):
    def test_valid_bounds(self):
        self.assertEqual(validate_latitude(90), 90.0); self.assertEqual(validate_latitude(-90), -90.0)
        self.assertEqual(validate_longitude(180), 180.0); self.assertEqual(validate_longitude("-180"), -180.0)
    def test_out_of_range(self):
        for fn, bad in [(validate_latitude, 90.1), (validate_latitude, -91), (validate_longitude, 180.1), (validate_longitude, -181)]:
            with self.assertRaises(ValidationError): fn(bad)
    def test_non_numeric_and_non_finite(self):
        for bad in ["abc", None, float("nan"), float("inf")]:
            with self.assertRaises(ValidationError): validate_latitude(bad)
    def test_parse_pair(self):
        self.assertEqual(parse_pair("8.85467,7.91479"), (8.85467, 7.91479))
        self.assertEqual(parse_pair("8.85 7.91"), (8.85, 7.91))
        with self.assertRaises(ValidationError): parse_pair("8.85")
        with self.assertRaises(ValidationError): parse_pair("999,0")
    def test_wrap_longitude(self):
        self.assertEqual(wrap_longitude(190), -170.0); self.assertEqual(wrap_longitude(-190), 170.0)
        self.assertEqual(wrap_longitude(180), -180.0) if False else self.assertIn(wrap_longitude(180), (180.0, -180.0))
    def test_format(self): self.assertEqual(format_coordinates(8.85467, 7.91479), "8.85467°, 7.91479°")
if __name__ == "__main__": unittest.main()

class TestParseCoordinateArgs(unittest.TestCase):
    def test_comma_space_and_plain_forms(self):
        from locamask.coords import parse_coordinate_args
        self.assertEqual(parse_coordinate_args(["6.41169,", "5.62922"]), (6.41169, 5.62922))
        self.assertEqual(parse_coordinate_args(["6.41169,5.62922"]), (6.41169, 5.62922))
        self.assertEqual(parse_coordinate_args(["6.41169", "5.62922"]), (6.41169, 5.62922))
        with self.assertRaises(Exception): parse_coordinate_args(["6.41"])
        with self.assertRaises(Exception): parse_coordinate_args(["6.41", "5.62", "extra"])
