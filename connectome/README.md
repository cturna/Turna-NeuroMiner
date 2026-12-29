# Connectome importer — NeuroLab v0.2

Fetch the real data separately from the [official MaleCNS v1.0 download page](https://male-cns.janelia.org/download/). Do not commit the bulk graph, tokens, private data or generated raw captures.

The official weighted edge file is approximately **1.1 GB** and licensed CC BY. It was not downloaded in this development environment. The importer was tested with local synthetic CSV, gzip CSV and Feather v2 fixtures, including large integer IDs. That is not validation of the full official dataset.

## Two-pass extraction

1. Read the local edge file and find the strongest incoming/outgoing neighbours of the specified seed IDs.
2. Select at most 2,000 nodes (default 128), then read again and aggregate directed edges within that set.
3. Filter aggregated counts by minimum weight, sort and cap at 50,000 edges. Record any truncation.
4. Save JSON with IDs as strings (no JavaScript precision loss), source metadata, input checksum, limits and seed IDs.
5. Open [NeuroLab](../lab/neuro-lab.html) locally and import the JSON. Connections represent structural counts; their positive illustrative propagation is not a measured synaptic sign or validated physiological model.

CSV is streamed with Python's standard library. The Feather path uses PyArrow IPC batches and Arrow membership filters instead of converting the entire graph into a Python data structure. Runtime and peak memory on the full export are not measured yet.

## Example: official MaleCNS file

Install PyArrow in a disposable research environment if needed:

```bash
python3 -m venv .venv
# activate the environment for your OS, then
python -m pip install pyarrow
```

From the repository root, after downloading the weighted connection file locally:

```bash
python connectome/import_graph.py \
  --edges data/raw/connectome-weights-male-cns-v1.0-minconf-0.5.feather \
  --seed 12781 --max-nodes 128 --min-weight 5 \
  --dataset "MaleCNS v1.0" \
  --source-url https://male-cns.janelia.org/download/ \
  --license "CC BY 4.0" --out local-graph.json
```

The example seed ID 12781 is the right DNge104 neuron identified in the official documentation. The command is a planned full-data run, not a result of a completed import. If the file has a different schema, pass `--columns PRE POST COUNT` explicitly. The default names are `body_pre body_post weight`; inspect the file schema before claiming compatibility.

### FlyWire CSV

For a matching local CSV export use `--columns pre_root_id post_root_id syn_count`, supply its correct provenance/terms and repeat `--seed` for the actual neuron IDs in that release. A graph may contain incomplete connections and selection bias. It is not a whole-brain simulation.

## Reproduce tests

```bash
cd connectome
python -m unittest -v
```

9 tests pass, including the optional Feather test when PyArrow is installed. No claim is made that the entire MaleCNS file was processed or that its biology was reproduced.

Reference: [Berg et al., Cell (2026)](https://research.google/pubs/sexual-dimorphism-in-the-complete-connectome-of-the-drosophila-male-central-nervous-system/).
Data credit: FlyEM (HHMI Janelia), University of Cambridge, MRC Laboratory of Molecular Biology and Google Research. Official data attribution is required when sharing a derived real subset.

## Real larval brain (v0.3)

For an already-tested public supplementary dataset, use
[`benchmark/prepare_larva.py`](../benchmark/README.md) to fetch and verify
Winding et al. 2023's actual Drosophila larval connection matrix. It creates
`benchmark/data/larva-viewer.json` for NeuroLab and the full native benchmark
graph. Adult MaleCNS remains a separate, not-yet-validated dataset.
