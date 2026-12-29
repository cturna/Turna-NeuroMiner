#!/usr/bin/env python3
"""Convert Winding et al. supplementary all-all matrix to CSR benchmark inputs.
Downloads only on explicit --download. Source is pinned by SHA-256.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import urllib.request
import zipfile
import numpy as np

URL = 'https://raw.githubusercontent.com/brain-networks/larval-drosophila-connectome/main/Supplementary-Data-S1.zip'
SHA = '8c1f43809ed5d527ba61b154e377cc21da26383a75eda8aab85ce05607a72a4c'
DOI = 'https://doi.org/10.1126/science.add9330'
MEMBER = 'Supplementary-Data-S1/all-all_connectivity_matrix.csv'

def prepare(source, out):
    actual = hashlib.sha256(source.read_bytes()).hexdigest()
    if actual != SHA:
        raise ValueError(f'Source SHA-256 mismatch: {actual}')
    with zipfile.ZipFile(source) as z:
        with io.TextIOWrapper(z.open(MEMBER), encoding='utf-8-sig', newline='') as f:
            reader = csv.reader(f)
            ids = next(reader)[1:]
            if len(set(ids)) != len(ids):
                raise ValueError('Duplicate column IDs')
            mat = np.empty((len(ids), len(ids)), dtype=np.int64)
            for i, row in enumerate(reader):
                if i >= len(ids) or row[0] != ids[i] or len(row) != len(ids)+1:
                    raise ValueError('Matrix IDs/dimensions mismatch')
                v = np.asarray(row[1:], dtype=np.float64)
                if not np.all(np.isfinite(v) & (v >= 0) & (v <= 1_000_000) & (v == np.floor(v))):
                    raise ValueError('Non-integer/invalid synapse counts')
                mat[i] = v.astype(np.int64)
            if i+1 != len(ids):
                raise ValueError('Missing matrix rows')
        with io.TextIOWrapper(z.open('Supplementary-Data-S1/annotations.csv'), encoding='utf-8-sig') as f:
            annot = {}
            for r in csv.DictReader(f):
                for key in ('left_id','right_id'):
                    annot[r[key]] = r['celltype']
    # The published adjacency uses presynaptic rows and postsynaptic columns.
    a,b = np.nonzero(mat)
    weights = mat[a,b]
    # Stimulus is an artificial protocol: 16 annotated sensory neurons, stable ID order.
    sensory = sorted((i for i,x in enumerate(ids) if annot.get(x)=='sensory'), key=lambda i:int(ids[i]))
    if len(sensory) < 16:
        raise ValueError('Insufficient annotated sensory neurons')
    stim = sensory[:16]
    out.mkdir(parents=True, exist_ok=True)
    with (out/'larva.graph').open('w') as f:
        f.write(f'{len(ids)} {len(a)} {len(stim)}\n')
        f.write(' '.join(map(str,stim))+'\n')
        for x,y,w in zip(a,b,weights):
            f.write(f'{x} {y} {w}\n')
    # Keep original biological identifiers for traceability. No external data upload.
    (out/'ids.json').write_text(json.dumps(ids)+'\n')
    summary = dict(source_url=URL, publication=DOI, source_sha256=actual,
                   source_matrix=MEMBER, neurons=len(ids), directed_pairs=len(a),
                   synapse_count_sum=int(weights.sum()), self_pairs=int((a==b).sum()),
                   max_pair_synapses=int(weights.max()), sensory_annotations_in_matrix=len(sensory),
                   stimulated_ids=[ids[i] for i in stim],
                   graph_sha256=hashlib.sha256((out/'larva.graph').read_bytes()).hexdigest(),
                   scope='All-all supplementary matrix; not all 3016 paper neurons or 548000 reported synapses.',
                   model='Unsigned structural counts, artificial stimulation; not measured physiology.')
    (out/'dataset.json').write_text(json.dumps(summary,indent=2)+'\n')
    # Viewer-sized induced subgraph around the sensory stimulus IDs.
    scores=mat[stim].sum(axis=0)+mat[:,stim].sum(axis=1)
    chosen=stim+[i for i in sorted(range(len(ids)),key=lambda i:(-int(scores[i]),int(ids[i]))) if i not in stim][:128-len(stim)]
    sub=mat[np.ix_(chosen,chosen)]; sa,sb=np.nonzero(sub)
    viewer={'schema':'turna-connectome/v1','kind':'structural-subgraph',
            'provenance':{'dataset':'Winding et al. 2023 / Drosophila larva, induced subgraph','source_url':DOI,'sha256':actual,'license':'Publicly accessible supplementary data; consult original terms for redistribution','seeds':[ids[i] for i in stim],'note':'Unsigned synapse counts, not calibrated physiology'},
            'nodes':[{'id':ids[i],'label':f'{ids[i]} · {annot.get(ids[i],"unknown")}','seed':i in stim} for i in chosen],
            'edges':[{'source':ids[chosen[x]],'target':ids[chosen[y]],'weight':int(sub[x,y])} for x,y in zip(sa,sb)]}
    (out/'larva-viewer.json').write_text(json.dumps(viewer,indent=2)+'\n')
    print(json.dumps(summary,indent=2))
    return mat, ids, stim, annot, summary

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, default=Path('benchmark/data/original.zip'))
    p.add_argument('--out',type=Path,default=Path('benchmark/data'))
    p.add_argument('--download',action='store_true')
    args=p.parse_args()
    if args.download and not args.source.exists():
        args.source.parent.mkdir(parents=True,exist_ok=True)
        with urllib.request.urlopen(URL,timeout=60) as r:
            raw=r.read(3_000_000)
        if hashlib.sha256(raw).hexdigest()!=SHA:
            raise ValueError('Downloaded data failed SHA-256 validation')
        args.source.write_bytes(raw)
    prepare(args.source,args.out)
if __name__=='__main__': main()
