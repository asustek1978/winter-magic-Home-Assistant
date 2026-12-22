"""Unit tests for runtime-independent configuration logic."""
from datetime import date
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location(
    "winter_magic_const", Path(__file__).parents[1] / "custom_components/winter_magic/const.py"
)
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)

class SettingsTests(unittest.TestCase):
    def test_default_winter(self):
        for d in [date(2026,12,1), date(2026,12,22), date(2027,1,1), date(2027,1,15)]:
            self.assertTrue(c.season_active(c.DEFAULTS, d))
        for d in [date(2027,1,16), date(2027,11,30), date(2027,6,1)]:
            self.assertFalse(c.season_active(c.DEFAULTS,d))

    def test_master_and_manual(self):
        self.assertFalse(c.season_active({**c.DEFAULTS,"enabled":False}, date(2026,12,22)))
        self.assertTrue(c.season_active({**c.DEFAULTS,"seasonal":False}, date(2027,6,1)))

    def test_same_year(self):
        s={**c.DEFAULTS,"start_date":"03-01","end_date":"04-01"}
        self.assertTrue(c.season_active(s,date(2027,3,14)))
        self.assertFalse(c.season_active(s,date(2027,12,14)))

    def test_day_validation(self):
        for good in ("12-01","02-29","01-15"):
            self.assertTrue(c.valid_day(good))
        for bad in ("13-01","02-30","foo","2-01","01-00",""):
            self.assertFalse(c.valid_day(bad))

    def test_normalization(self):
        x=c.normalized({"enabled":False,"brightness":999,"speed":20.1,"snow":"true","effect":"bad","size":50,"bad":True})
        self.assertFalse(x["enabled"])
        self.assertEqual(x["brightness"],70)
        self.assertEqual(x["speed"],20)
        self.assertFalse(x["snow"])
        self.assertEqual(x["effect"],"rainbow")
        self.assertEqual(x["size"],50)
        self.assertNotIn("bad",x)

if __name__=="__main__":
    unittest.main()
