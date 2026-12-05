import unittest
from locamask.models import Profile, LocationState
class TestModels(unittest.TestCase):
    def test_profile_round_trip(self):
        p = Profile("school-gate", 8.84979, 7.87825, note="example")
        self.assertEqual(Profile.from_dict(p.to_dict()), p)
    def test_profile_rejects_bad_coords(self):
        with self.assertRaises(Exception): Profile("x", 999, 0)
        with self.assertRaises(Exception): Profile("", 0, 0)
    def test_state_round_trip(self):
        s = LocationState(enabled=True, profile_name="school-gate", latitude=8.84979, longitude=7.87825)
        self.assertEqual(LocationState.from_dict(s.to_dict()), s)
    def test_state_rejects_half_coordinates(self):
        with self.assertRaises(Exception): LocationState(latitude=1.0).validate()
if __name__ == "__main__": unittest.main()
