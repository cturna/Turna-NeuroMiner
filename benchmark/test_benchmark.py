#!/usr/bin/env python3
import json
from pathlib import Path
import subprocess as sp
import tempfile
import unittest
import numpy as np
from plot_larva import simulate
from prepare_larva import prepare, SHA

ROOT=Path(__file__).resolve().parent
class NativeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.path=Path(cls.tmp.name);cls.exe=cls.path/'bench'
        sp.run(['g++','-O3','-std=c++17','-Wall','-Wextra','-fopenmp',str(ROOT/'neuro_bench.cpp'),'-o',str(cls.exe)],check=True)
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def run_graph(self, data, steps=50, copies=1, backend='cpu', threads=1):
        path=self.path/'fixture';path.write_text(data)
        return sp.run([str(self.exe),str(path),backend,str(steps),'2',str(copies),str(threads)],capture_output=True,text=True)
    def test_exact_independent_reference(self):
        mat=np.array([[0,2,0],[0,0,1],[1,0,0]],dtype=np.int64)
        _,counts,digest=simulate(mat,[0],50)
        r=self.run_graph('3 3 1\n0\n0 1 2\n1 2 1\n2 0 1\n')
        self.assertEqual(r.returncode,0,r.stderr);out=json.loads(r.stdout)
        self.assertEqual(out['total_spikes'],int(counts.sum()));self.assertEqual(out['state_digest_fnv1a64'],digest)
        self.assertTrue(out['exact_cpu_reference'])
    def test_copies_and_threads(self):
        data='2 1 1\n0\n0 1 2\n'
        single=json.loads(self.run_graph(data).stdout)
        replicated=json.loads(self.run_graph(data,copies=4,threads=2).stdout)
        self.assertEqual(replicated['total_spikes'],single['total_spikes']*4)
        self.assertEqual(replicated['nodes'],8)
    def test_no_stimulus_silent(self):
        r=json.loads(self.run_graph('2 2 0\n\n0 1 7\n1 0 7\n').stdout)
        self.assertEqual(r['total_spikes'],0)
    def test_no_cuda_fallback(self):
        r=self.run_graph('1 0 0\n\n',backend='cuda:0');self.assertNotEqual(r.returncode,0);self.assertIn('no silent CPU fallback',r.stderr)
    def test_invalid_inputs(self):
        for text in ['2 1 1\n0\n0 2 9\n','2 2 0\n\n0 1 1\n0 1 2\n','2 0 2\n0 0\n','1 0 0\n\nextra']:
            self.assertNotEqual(self.run_graph(text).returncode,0)
    def test_wrong_archive(self):
        f=self.path/'bad.zip';f.write_bytes(b'wrong source')
        with self.assertRaisesRegex(ValueError,'SHA-256 mismatch'):prepare(f,self.path)
if __name__=='__main__':unittest.main(verbosity=2)
