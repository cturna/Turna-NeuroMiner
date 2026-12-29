import csv
import gzip
import json
import tempfile
import unittest
from pathlib import Path
from import_graph import extract, digest

ROWS = [
    ("720575940000000001","2",3),("720575940000000001","2",4),
    ("3","720575940000000001",6),("720575940000000001","4",1),
    ("2","3",2),("3","2",2),("99","100",100),
]
SEED="720575940000000001"
KW=dict(dataset="Synthetic test fixture",source_url="https://example.invalid/synthetic",license_name="Synthetic fixture")


class ImportTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.base=Path(self.temp.name)
        self.csv=self.base/"fixture.csv"
        with self.csv.open("w",newline="") as f:
            w=csv.writer(f);w.writerow(["body_pre","body_post","weight"]);w.writerows(ROWS)

    def tearDown(self):
        self.temp.cleanup()

    def test_strongest_neighbors_and_aggregation(self):
        g=extract(self.csv,[SEED],max_nodes=3,**KW)
        self.assertEqual([x["id"] for x in g["nodes"]],[SEED,"2","3"])
        self.assertEqual(len(g["edges"]),4)
        self.assertEqual(g["edges"][0],{"source":SEED,"target":"2","weight":7})
        self.assertEqual(g["provenance"]["sha256"],digest(self.csv))
        self.assertEqual(g["kind"],"structural-subgraph")

    def test_min_weight_after_aggregation(self):
        g=extract(self.csv,[SEED],max_nodes=3,min_weight=5,**KW)
        self.assertEqual([x["weight"] for x in g["edges"]],[7,6])

    def test_edge_cap_disclosed(self):
        g=extract(self.csv,[SEED],max_nodes=3,max_edges=1,**KW)
        self.assertEqual(g["provenance"]["candidate_edges"],4)
        self.assertEqual(g["provenance"]["dropped_edges"],3)

    def test_unknown_seed(self):
        with self.assertRaises(ValueError):
            extract(self.csv,["absent"],**KW)

    def test_gzip(self):
        p=self.base/"fixture.csv.gz"
        with gzip.open(p,"wb") as f:f.write(self.csv.read_bytes())
        self.assertEqual(extract(p,[SEED],max_nodes=3,**KW)["edges"],
                         extract(self.csv,[SEED],max_nodes=3,**KW)["edges"])

    def test_precision_and_json(self):
        g=json.loads(json.dumps(extract(self.csv,[SEED],**KW)))
        self.assertEqual(g["nodes"][0]["id"],SEED)
        self.assertIsInstance(g["nodes"][0]["id"],str)

    def test_custom_columns(self):
        p=self.base/"flywire.csv"
        p.write_text("pre_root_id,post_root_id,syn_count\n"+SEED+",2,5\n")
        g=extract(p,[SEED],columns=("pre_root_id","post_root_id","syn_count"),**KW)
        self.assertEqual(g["edges"][0]["weight"],5)

    def test_feather_matches_csv(self):
        try:
            import pyarrow as pa
            import pyarrow.feather as pf
        except ImportError:
            self.skipTest("PyArrow optional")
        p=self.base/"fixture.feather"
        pf.write_feather(pa.table({"body_pre":[int(r[0]) for r in ROWS],
            "body_post":[int(r[1]) for r in ROWS],"weight":[r[2] for r in ROWS]}),p)
        self.assertEqual(extract(p,[SEED],max_nodes=3,**KW)["edges"],
                         extract(self.csv,[SEED],max_nodes=3,**KW)["edges"])

    def test_reject_bad_weight(self):
        self.csv.write_text("body_pre,body_post,weight\n"+SEED+",2,-1\n")
        with self.assertRaises(ValueError):extract(self.csv,[SEED],**KW)


if __name__=="__main__":
    unittest.main()
