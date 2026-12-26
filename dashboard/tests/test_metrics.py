"""Run with python -m unittest discover -s tests -v from dashboard/."""
from pathlib import Path
import sys
import unittest
import pandas as pd

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from data_access import Filters, LAUNCH, load_bundle, apply_filters
from metrics import summarize, grouped, experiment_table

class DashboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.orders,cls.users,cls.overhead,cls.meta = load_bundle()
        cls.cities = tuple(sorted(cls.users.city.unique()))
        cls.groups = ("control","free_delivery")
        cls.bands = tuple(f"{h:02d}-{h+3:02d}" for h in range(0,24,4))
        cls.filters = Filters(cls.cities,tuple(range(1,17)),LAUNCH,pd.Timestamp(cls.meta["date_max"]),
                               cls.bands,("Day","Night"),cls.groups)
        cls.f = apply_filters(cls.orders,cls.filters)
        cls.h = apply_filters(cls.overhead,cls.filters)

    def test_full_launch_reconciles(self):
        s = summarize(self.f,self.h)
        self.assertEqual(s["orders"],173726)
        self.assertAlmostEqual(s["margin"],self.meta["launch_margin_inr"],places=3)
        self.assertAlmostEqual(s["net_gmv"],95121024.41,places=2)
        self.assertAlmostEqual(s["night_repeat"],7687/8968,places=10)

    def test_grouped_totals(self):
        g = grouped(self.f,self.h,["city","order_period"])
        self.assertEqual(int(g.orders.sum()),len(self.f))
        self.assertAlmostEqual(g.margin.sum(),summarize(self.f,self.h)["margin"],places=3)

    def test_city_period_band_and_date_filters(self):
        f = Filters(("Hyderabad",),(9,),LAUNCH,pd.Timestamp("2026-10-04"),
                    ("00-03",),("Night",),("free_delivery",))
        b = apply_filters(self.orders,f)
        self.assertGreater(len(b),0)
        self.assertTrue(b.city.eq("Hyderabad").all() and b.week.eq(9).all())
        self.assertTrue(b.order_period.eq("Night").all() and b["group"].eq("free_delivery").all())
        self.assertTrue(b.date.between(f.start,f.end).all() and b.hour_band.eq("00-03").all())

    def test_empty_and_overhead(self):
        empty = self.f.iloc[:0]
        overhead = self.h.iloc[:0].copy()
        overhead = pd.DataFrame([{"city":"Hyderabad","order_period":"Night","fixed_cost":2300.0}])
        s = summarize(empty,overhead)
        self.assertEqual(s["orders"],0)
        self.assertEqual(s["margin"],-2300)
        self.assertTrue(pd.isna(s["aov"]))
        g = grouped(empty,overhead,["city","order_period"])
        self.assertEqual(g.margin.sum(),-2300)

    def test_experiment_includes_zero_order_users(self):
        t = experiment_table(self.f,self.h,self.users,self.groups).set_index("group")
        self.assertEqual(t.assigned_users.sum(),len(self.users))
        self.assertEqual(t.loc["free_delivery","night_orders"],15754)
        self.assertEqual(t.loc["control","night_orders"],13589)
        self.assertAlmostEqual(t.loc["free_delivery","margin_per_user"],315.303958937656,places=6)
        self.assertAlmostEqual(t.loc["control","margin_per_user"],322.768988801710,places=6)

    def test_no_group_filter_leak(self):
        f = Filters(self.cities,(9,),LAUNCH,pd.Timestamp("2026-10-04"),self.bands,
                    ("Day","Night"),("control",))
        self.assertTrue(apply_filters(self.orders,f)["group"].eq("control").all())
        self.assertEqual(set(apply_filters(self.orders,f,include_groups=False)["group"]),set(self.groups))

if __name__ == "__main__":
    unittest.main()
