import unittest
from app.data import generate,supervised,split,FEATURES
from app.model import Lab
class ResearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.lab=Lab()
    def test_seed_and_bounds(self):
        a=generate();self.assertEqual(a,generate());self.assertEqual(len(a),720)
        self.assertTrue(all(0<=r[k]<=100 for r in a for k in FEATURES))
    def test_temporal_split(self):
        tr,va,te=split(supervised(generate()))
        self.assertEqual([len(tr),len(va),len(te)],[420,120,120])
        self.assertLessEqual(max(r["target_year"] for r in tr),min(r["year"] for r in va))
        self.assertLessEqual(max(r["target_year"] for r in va),min(r["year"] for r in te))
        self.assertTrue(all(r["target_year"]==r["year"]+1 for r in tr+va+te))
        self.assertNotIn("target",FEATURES);self.assertNotIn("target_year",FEATURES)
    def test_model_selection(self):
        lab=self.lab
        self.assertEqual(lab.selected,min(lab.validation,key=lambda k:lab.validation[k]["mae"]))
        self.assertEqual(sum(m["n"] for m in lab.metrics_by_region.values()),120)
        self.assertTrue(all(0<=p["prediction"]<=100 for p in lab.predictions))
    def test_scenario_no_change(self):
        d=self.lab.scenario("DEMO-001",{})
        self.assertAlmostEqual(d["delta"],0);self.assertEqual(d["target_year"],2027)
        with self.assertRaises(ValueError):self.lab.scenario("nonexistent",{})
        with self.assertRaises(ValueError):self.lab.scenario("DEMO-001",{"adoption":20})
        with self.assertRaises(ValueError):self.lab.scenario("DEMO-001",{"connectivity":31})
    def test_bootstrap(self):
        b=self.lab.evidence["paired_mae_improvement_over_persistence"]
        self.assertLessEqual(b["lower"],b["upper"]);self.assertEqual(b["draws"],1000)
    def test_api(self):
        from fastapi.testclient import TestClient
        from app.api import app
        with TestClient(app) as c:
            self.assertEqual(c.get("/").status_code,200);self.assertEqual(c.get("/results").json()["observations"],720)
            self.assertEqual(len(c.get("/predictions").json()),120)
            self.assertEqual(c.post("/scenario",json={"economy":"DEMO-001","digital_skills":10}).status_code,200)
            self.assertEqual(c.post("/scenario",json={"economy":"DEMO-001","digital_skills":31}).status_code,422)
