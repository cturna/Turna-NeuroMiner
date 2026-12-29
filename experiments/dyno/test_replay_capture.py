import json
import tempfile
import unittest
from pathlib import Path
from event_logger import simulated_trace, write_csv,read_csv
from replay_capture import read_windows,replay

class ReplayTests(unittest.TestCase):
    def setUp(self):
        self.rows,self.windows=simulated_trace()

    def test_no_annotations_no_recall(self):
        kept,result=replay(self.rows)
        self.assertEqual(result["annotation_source"],"none")
        self.assertNotIn("event_retention_pct",result["methods"]["lif"])
        self.assertEqual(len(kept["lif"][0]),494)

    def test_annotated_capture(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);csv=root/"run.csv";ann=root/"events.json"
            write_csv(csv,self.rows)
            ann.write_text(json.dumps([{"name":n,"start_s":a,"end_s":b} for n,a,b in self.windows]))
            rows=read_csv(csv);labels=read_windows(ann,rows);_,result=replay(rows,labels)
            self.assertEqual(result["methods"]["lif"]["event_windows_at_least_90_pct"],6)
            self.assertEqual(result["methods"]["delta"]["event_windows_at_least_90_pct"],6)

    def test_out_of_range_annotation(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"labels.json";p.write_text('[{"name":"bad","start_s":-1,"end_s":3}]')
            with self.assertRaises(ValueError):read_windows(p,self.rows)

    def test_bad_threshold(self):
        for v in (0,-1,float("nan"),float("inf")):
            with self.assertRaises(ValueError):replay(self.rows,delta_threshold=v)

if __name__=="__main__":unittest.main()
