import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from .data import pairs, FIELDS
from .models import fit_year, CONTEXT, MODELS
from .ablate import permute
from .report import interval


class Study(unittest.TestCase):
    def setUp(self):
        frame = pd.DataFrame(dict(iso=["AAA"]*7,year=range(2000,2007)))
        for name in FIELDS.values():
            frame[name] = np.arange(7,dtype=float)
        self.panel = frame

    def test_no_gap_bridging(self):
        self.assertTrue(pairs(self.panel.drop(index=3)).empty)

    def test_calendar_and_delay(self):
        r = pairs(self.panel,1).iloc[0]
        self.assertEqual((r.date,r.target,r.bb,r.mobile),(2003,3,2,1))

    def test_future_fields(self):
        original = pairs(self.panel).iloc[0]
        self.panel.loc[3:,list(FIELDS.values())] = 999
        after = pairs(self.panel).iloc[0]
        pd.testing.assert_series_equal(original.drop("target"),after.drop("target"))
        self.assertNotEqual(original.target,after.target)

    def test_reject_overlap(self):
        x = pairs(self.panel)
        with self.assertRaises(ValueError):
            fit_year(x,x)

    def test_shuffle(self):
        x = pd.concat([pairs(self.panel),pairs(self.panel.assign(mobile=12))],ignore_index=True)
        z = permute(x,5)
        pd.testing.assert_frame_equal(x.drop(columns=CONTEXT),z.drop(columns=CONTEXT))
        pd.testing.assert_frame_equal(x.groupby("date")[CONTEXT].sum(),z.groupby("date")[CONTEXT].sum())

    def test_paired_interval(self):
        p = pd.DataFrame(dict(iso=list("AAB"),full=[1,2,3],last=[2,3,4],target=[1,2,3]))
        np.testing.assert_allclose(interval(p,"last","iso",100),[-1,-1])

    def test_ledgers(self):
        metrics = pd.read_csv("results/metrics.csv")
        for case,filename in [("main","main"),("delayed","lagged"),("transfer","transfer")]:
            p = pd.read_csv(Path("results")/(filename+".csv"))
            self.assertEqual(len(p),1803)
            self.assertFalse(p.duplicated(["iso","date"]).any())
            self.assertTrue((p[MODELS]>=0).all().all())
            np.testing.assert_allclose(p.blend,p.weight*p.full+(1-p.weight)*p.drift,atol=1e-7)
            expected = metrics[metrics["sample"]==case].set_index("model").mae
            for m in MODELS:
                self.assertAlmostEqual(abs(p[m]-p.target).mean(),expected[m],places=6)


if __name__ == "__main__":
    unittest.main()
