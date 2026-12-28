import math
import tempfile
import unittest
from pathlib import Path
from event_logger import simulated_trace, select, evaluate, read_csv, write_csv, validate, run


class EventLoggerTests(unittest.TestCase):
    def setUp(self):
        self.rows, self.windows = simulated_trace()

    def test_trace_is_reproducible(self):
        self.assertEqual(self.rows, simulated_trace()[0])
        self.assertEqual(len(self.rows), 2400)

    def test_keep_all_missing_and_edges(self):
        for method in ("periodic", "delta", "lif"):
            k, t = select(self.rows, method)
            self.assertEqual(k, sorted(set(k)))
            self.assertEqual((k[0], k[-1]), (0, len(self.rows)-1))
            self.assertTrue(all(i in k for i, (_, rpm) in enumerate(self.rows) if rpm is None))

    def test_no_trigger_on_constant_signal(self):
        rows = [(i/20, 6000.0) for i in range(100)]
        for method in ("delta", "lif"):
            self.assertEqual(select(rows,method)[1], [])

    def test_impulse_retention(self):
        for method in ("delta", "lif"):
            k, _ = select(self.rows, method)
            self.assertIn(1005,k)
            self.assertIn(1000,k)
            self.assertIn(1015,k)

    def test_periodic_misses_non_aligned_impulse(self):
        k, _ = select(self.rows,"periodic")
        self.assertNotIn(1005,k)

    def test_low_retention_and_event_coverage(self):
        for seed in (42,43,44):
            rows, windows=simulated_trace(seed)
            m = run(rows, windows)
            for method in ("delta","lif"):
                self.assertLess(m[method]["retention_pct"],50)
                self.assertEqual(m[method]["event_retention_pct"]["one_sample_spike"],100)
                self.assertEqual(m[method]["missing_preserved"], m[method]["missing_total"])

    def test_validation(self):
        bad=[[], [(0,1)], [(0,1),(0,2)], [(0,1),(1,-1)], [(0,1),(1,math.nan)], [(0,1),(math.inf,2)]]
        for rows in bad:
            with self.assertRaises(ValueError):
                validate(rows)

    def test_csv_roundtrip_and_missing_value(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"input.csv"
            write_csv(p,self.rows)
            self.assertEqual(read_csv(p),self.rows)

    def test_budget_matched_benchmark(self):
        from benchmark import benchmark
        b=benchmark()
        self.assertEqual(b["calibration"]["seed"],41)
        self.assertEqual([r["seed"] for r in b["runs"]],[42,43,44])
        self.assertLessEqual(abs(b["calibration"]["lif_kept"]-b["calibration"]["delta_kept"]),12)
        for method in ("matched_delta","lif"):
            self.assertEqual(b["summary"][method]["windows_covered"],18)
            self.assertEqual(b["summary"][method]["missing_samples_preserved"],30)
        self.assertLess(b["summary"]["periodic_4hz"]["windows_covered"],18)


if __name__ == "__main__":
    unittest.main()
