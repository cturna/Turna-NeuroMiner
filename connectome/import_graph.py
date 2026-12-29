#!/usr/bin/env python3
"""Extract a bounded induced graph from a local MaleCNS Feather or edge CSV.

No network requests. Provenance is reported, not independently authenticated.
Weights are structural counts, not measured dynamical strengths.
"""
import argparse
import csv
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def csv_rows(path, columns, ids, incident):
    opener = gzip.open if str(path).lower().endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not set(columns) <= set(reader.fieldnames):
            raise ValueError(f"Required columns: {', '.join(columns)}")
        for r in reader:
            a, b = r[columns[0]].strip(), r[columns[1]].strip()
            if (a in ids or b in ids) if incident else (a in ids and b in ids):
                yield a, b, int(r[columns[2]])


def feather_rows(path, columns, ids, incident):
    try:
        import pyarrow as pa
        import pyarrow.compute as pc
        import pyarrow.ipc as ipc
    except ImportError as exc:
        raise RuntimeError("Feather requires pyarrow; install it in a separate venv") from exc
    with pa.memory_map(str(path), "r") as source:
        reader = ipc.open_file(source)  # Feather v2 / Arrow IPC
        indices = [reader.schema.get_field_index(c) for c in columns]
        if min(indices) < 0:
            raise ValueError(f"Required columns: {', '.join(columns)}")
        for i in range(reader.num_record_batches):
            batch = reader.get_batch(i)
            a, b, w = (batch.column(j) for j in indices)
            def match(col):
                if pa.types.is_integer(col.type):
                    try:
                        values = pa.array([int(x) for x in ids], type=col.type)
                    except (ValueError, OverflowError) as exc:
                        raise ValueError("Seed IDs are incompatible with numeric Feather IDs") from exc
                    return pc.is_in(col, value_set=values)
                if pa.types.is_string(col.type) or pa.types.is_large_string(col.type):
                    return pc.is_in(col, value_set=pa.array(list(ids), type=col.type))
                raise ValueError(f"Unsupported ID type: {col.type}")
            mask = (pc.or_(match(a), match(b)) if incident
                    else pc.and_(match(a), match(b)))
            mask = pc.fill_null(mask, False)
            for x, y, z in zip(pc.filter(a, mask).to_pylist(),
                               pc.filter(b, mask).to_pylist(),
                               pc.filter(w, mask).to_pylist()):
                if x is None or y is None or z is None:
                    raise ValueError("Missing selected edge values")
                if isinstance(z, bool) or int(z) != z:
                    raise ValueError("Weights must be integer synaptic counts")
                yield str(x), str(y), int(z)


def rows(path, columns, ids, incident):
    if str(path).lower().endswith((".feather", ".arrow")):
        yield from feather_rows(path, columns, ids, incident)
    else:
        yield from csv_rows(path, columns, ids, incident)


def valid_id(x):
    return isinstance(x, str) and 0 < len(x) <= 128 and not any(c.isspace() for c in x)


def extract(path, seeds, *, max_nodes=128, min_weight=1,
            max_edges=50000, columns=("body_pre", "body_post", "weight"),
            dataset, source_url, license_name):
    if not (1 <= max_nodes <= 2000 and 1 <= max_edges <= 50000 and min_weight >= 1):
        raise ValueError("Limits: 1–2000 nodes, 1–50000 edges, positive minimum weight")
    seeds = set(seeds)
    if not seeds or len(seeds) > max_nodes or not all(valid_id(x) for x in seeds):
        raise ValueError("Provide unique, nonempty seed IDs within the node limit")
    if not dataset.strip() or not source_url.startswith("https://") or not license_name.strip():
        raise ValueError("Dataset, HTTPS source URL and license are required")
    if len(set(columns)) != 3:
        raise ValueError("Edge columns must be distinct")
    path = Path(path)
    initial_stat = path.stat()
    initial_sig = (initial_stat.st_size, initial_stat.st_mtime_ns)
    scores = Counter()
    seen = set()
    for a, b, w in rows(path, columns, seeds, True):
        if not valid_id(a) or not valid_id(b) or not 1 <= w <= 1_000_000_000:
            raise ValueError("Invalid selected edge ID or weight")
        seen.update((a, b))
        if a in seeds and b not in seeds:
            scores[b] += w
        if b in seeds and a not in seeds:
            scores[a] += w
    missing = seeds - seen
    if missing:
        raise ValueError("No edges found for requested seeds: " + ", ".join(sorted(missing)))
    neighbors = sorted(scores, key=lambda x: (-scores[x], x))[:max_nodes-len(seeds)]
    ids = seeds | set(neighbors)
    edges = Counter()
    for a, b, w in rows(path, columns, ids, False):
        if not valid_id(a) or not valid_id(b) or not 1 <= w <= 1_000_000_000:
            raise ValueError("Invalid selected edge ID or weight")
        edges[a, b] += w
    eligible = [(a, b, w) for (a, b), w in edges.items() if w >= min_weight]
    if any(w > 1_000_000_000 for _, _, w in eligible):
        raise ValueError("Aggregated count exceeds viewer bound")
    eligible.sort(key=lambda e: (-e[2], e[0], e[1]))
    retained = eligible[:max_edges]
    h = digest(path)
    final_stat = path.stat()
    if (final_stat.st_size, final_stat.st_mtime_ns) != initial_sig:
        raise ValueError("Input file changed during extraction")
    return {"schema": "turna-connectome/v1", "kind": "structural-subgraph",
            "provenance": {"dataset": dataset, "source_url": source_url,
                "license": license_name, "input_file": path.name, "sha256": h,
                "seeds": sorted(seeds), "max_nodes": max_nodes,
                "min_weight": min_weight, "max_edges": max_edges,
                "edge_columns": list(columns), "candidate_edges": len(eligible),
                "dropped_edges": len(eligible)-len(retained),
                "note": "User-supplied source metadata. Structural counts only; no verified signs or physiological parameters."},
            "nodes": [{"id": x, "label": x, "seed": x in seeds}
                for x in sorted(ids, key=lambda x: (x not in seeds,x))],
            "edges": [{"source": a, "target": b, "weight": w} for a,b,w in retained]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--edges", type=Path, required=True)
    p.add_argument("--seed", action="append", required=True, help="Repeat for additional neuron IDs")
    p.add_argument("--dataset", required=True, help="Example: MaleCNS v1.0")
    p.add_argument("--source-url", required=True)
    p.add_argument("--license", required=True, dest="license_name")
    p.add_argument("--columns", nargs=3, default=("body_pre","body_post","weight"))
    p.add_argument("--max-nodes", type=int, default=128)
    p.add_argument("--min-weight", type=int, default=1)
    p.add_argument("--max-edges", type=int, default=50000)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    result = extract(a.edges,a.seed,max_nodes=a.max_nodes,min_weight=a.min_weight,
        max_edges=a.max_edges,columns=tuple(a.columns),dataset=a.dataset,
        source_url=a.source_url,license_name=a.license_name)
    with a.out.open("x", encoding="utf-8") as f:
        json.dump(result,f,indent=2,ensure_ascii=False)
        f.write("\n")
    print(f"{len(result['nodes'])} nodes · {len(result['edges'])} directed edges · {result['provenance']['sha256']}")


if __name__ == "__main__":
    main()
