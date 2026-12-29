# NeuroLab v0.2 — explore neural dynamics

Open `neuro-lab.html` in a recent browser (locally; no server or network
needed). Choose an input target, enable a stimulus, click Run or Step,
pause/reset, and watch the directed topology, spike raster, membrane
state and population activity. Import a bounded JSON graph from the
[connectome importer](../connectome/README.md), or restore the original
96-node synthetic graph.

![Actual deterministic simulation graph, not biological morphology](../assets/neural-dynamics.png)

## What it means

- Each node is a simple dimensionless leaky integrator with normalized
  threshold 1, reset 0, and a two-step refractory counter. A spike affects
  outgoing neighbors on the next step. The teaching model uses a
  nominal 1 ms step and decay constant 20 ms, not fitted parameters.
- The synthetic topology has 96 nodes and 480 directed edges, with
  deterministic positive and negative connections. Imported structural
  counts are log-scaled into **positive** illustrative coupling only;
  no neurotransmitter predictions, conductances or physiological signs
  have been incorporated.
- A 1,000-step seeded-free deterministic synthetic run with group stimulus
  0.35 produced 12,129 spikes, and all 96 nodes fired at least once.
  No-input control stays silent. These are software results, not measured
  fly activity. A connectome is a structural map, not a complete dynamical model.
- The visible graph is schematic, at most 180 nodes / 1,800 lines. The
  solver accepts up to 2,000 nodes / 50,000 edges, while the raster shows
  only the first 96. Unseen nodes still participate. Large graph performance
  has not been measured. No hashing or hardware control runs on this page.
- Changing the selected neuron clears plotted history. The export contains
  only the last 200 samples and current settings, not a complete replay log.

## Tests and plot regeneration

```bash
cd lab
node test-neurolab.mjs synthetic_trace.json
node test-ui-contract.mjs
python3 plot_neuro.py --trace synthetic_trace.json --out ../assets/neural-dynamics.png
```

The plotting dependency is optional matplotlib. The UI contract test uses
a mocked DOM/canvas: loading, stepping, run/pause, target selection, export,
graph import/rejection, reset and hidden-tab logic are exercised. A full
browser/layout smoke test could not run because the execution environment
has no working Chromium installation. User-side interactive validation
remains outstanding.

The repository does not include raw research datasets and makes no
performance, energy-efficiency or neural mining claims.
