import unittest
from locamask.geo import destination_point, haversine_km, initial_bearing_deg, random_within_radius
class TestGeo(unittest.TestCase):
    def test_zero_distance(self): self.assertAlmostEqual(haversine_km(8.85,7.91,8.85,7.91), 0.0)
    def test_known_distance_school_presets(self):
        d = haversine_km(8.84979,7.87825,8.95533,7.70401)
        self.assertTrue(20 < d < 26, d)  # ~22.6 km between the two example presets
    def test_bearing_east(self): self.assertAlmostEqual(initial_bearing_deg(0,0,0,1), 90.0, places=5)
    def test_bearing_north(self): self.assertAlmostEqual(initial_bearing_deg(0,0,1,0), 0.0, places=5)
    def test_destination_round_trip(self):
        lat, lon = destination_point(8.85467,7.91479, 45, 10)
        self.assertAlmostEqual(haversine_km(8.85467,7.91479,lat,lon), 10.0, delta=0.05)
    def test_random_within_radius_and_seeded(self):
        a = random_within_radius(8.85467,7.91479,5,seed=42)
        b = random_within_radius(8.85467,7.91479,5,seed=42)
        self.assertEqual(a,b)
        self.assertLessEqual(haversine_km(8.85467,7.91479,*a), 5.01)
    def test_random_invalid_radius(self):
        with self.assertRaises(Exception): random_within_radius(0,0,0)
if __name__ == "__main__": unittest.main()
