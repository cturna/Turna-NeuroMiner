# v0.3 — Real-connectome & native CUDA research bench

## Data: a real reconstructed Drosophila larval brain

The source is Winding et al., *The connectome of an insect brain*, Science
379, eadd9330 (2023), [DOI](https://doi.org/10.1126/science.add9330),
[public author manuscript](https://pmc.ncbi.nlm.nih.gov/articles/PMC7614541/).
The paper reports 3,016 neurons and about 548,000 synapses. We downloaded
its Supplementary Data S1 archive from the [research mirror](https://github.com/brain-networks/larval-drosophila-connectome)
and verified the Git blob and SHA-256. The actual `all-all_connectivity_matrix.csv`
contains **2,952 neuron IDs, 110,677 nonzero directed pairs, and a sum of
352,611 synapse counts** (537 self-pairs). These are matrix statistics, NOT
the entire reconstruction's reported totals. See [dataset record](results/larva-dataset.json).
Rows are presynaptic, columns postsynaptic. The local converter preserves the
original biological IDs and uses 16 annotated sensory IDs as artificial input.
Weights are positive structural counts; no physiological neurotransmitter signs,
voltage, refractory time, conduction delays or anatomical positions are inferred.

The original data archive is not redistributed here; the downloader checks
its exact SHA-256 and refuses changed content. Cite Winding et al. when using
these outputs and consult original data terms before redistribution. The plot
and summary are independently computed from the downloaded supplementary data.
Adult MaleCNS and FlyWire are distinct datasets and are not validated here.

![Real connectivity, degree distribution, simulated raster and measured CPU scalability](../assets/real-connectome.png)

## Your Ubuntu 24.04 / 2 × RTX 3050 6 GB machine

Install a compatible NVIDIA driver and CUDA **toolkit** (nvcc), not only the
driver. See [NVIDIA Linux install guide](https://docs.nvidia.com/cuda/cuda-installation-guide-linux/)
and [CUDA programming guide](https://docs.nvidia.com/cuda/cuda-programming-guide/).
Keep the existing server drivers unless a toolkit/driver compatibility check
actually requires a change. No root privileges are required for running our code.
Use the normal NVIDIA toolkit environment on PATH. The default build target is
`sm_86` for RTX 3050 (Ampere); change `--arch` for other GPUs. Use a host g++
version supported by the installed nvcc. Start with GPU jobs idle to avoid
interference from Ollama, then optionally repeat under your regular workloads.

```bash
cd Turna-NeuroMiner
python3 -m venv .venv
source .venv/bin/activate
pip install numpy scipy matplotlib
nvidia-smi
nvcc --version
python benchmark/prepare_larva.py --download
python benchmark/test_benchmark.py
python benchmark/run_benchmark.py --devices cuda:0 cuda:1 --cpu-threads 1 --concurrent-gpus
```

This produces `benchmark/results-local/report.json` with CPU and each GPU's
actual device identity, runtime distribution, model digest, throughput, exact
CPU match, device memory size and CUDA array allocation. For a stronger
multi-core CPU baseline repeat with `--cpu-threads 8 --out benchmark/results-local/report-8threads.json`.
For additional stress tests use `--copies 1 4 16 64 --steps 200`; every copy
is an independent replica of the same matrix, not a larger biological brain.
Two independent processes can run concurrently; **6 + 6 GB is not a single
12 GB allocation**. Concurrent GPU entries are per-device results, not measured
system aggregate throughput. GPU timing excludes uploads, allocations, downloads,
and the CPU reference check; includes launch overhead and a final sync.
One full warmup + five measured repeats by default; median and nearest-rank p95.
Five repeats give only a coarse p95. Edge checks/s are not spikes/s, biological
synapses/s or Bitcoin hash/s. CUDA array bytes are a calculated buffer footprint,
not measured peak VRAM use. No energy/power or hashrate is measured. The
standalone native C++ CUDA kernel does not require PyTorch or an ML framework.

If CUDA is absent or not compiled, the CUDA command stops with an explicit error;
it never runs a CPU job disguised as GPU. CPU-only runs must be selected explicitly:

```bash
python benchmark/run_benchmark.py --cpu-only
python benchmark/plot_larva.py --source benchmark/data/original.zip \
  --report benchmark/results-local/report.json --out benchmark/results-local/larva.png
```

### Live graphs

Open `lab/neuro-lab.html` and import `benchmark/data/larva-viewer.json` generated
by `prepare_larva.py` (128 real neurons and the induced connections). This
browser panel is a separate illustrative model, not the native benchmark or
anatomical render. The benchmark graph uses the entire supplementary matrix.

### Actual local baseline (not RTX 3050)

2026-12-29, one CPU thread on a virtualized AMD EPYC 9V74, g++ 14.2.0,
500 steps, five repeats, one full warmup, exact CPU and independent SciPy match
for the 1× run. The report [JSON](results/larva-cpu-report.json) records timings.

| Workload | Nodes | Directed pairs | Median | Million edge checks/s | Spikes |
|---|---:|---:|---:|---:|---:|
| Real structural matrix | 2,952 | 110,677 | 59.25 ms | 934.0 | 1,135 |
| 4 independent replicas | 11,808 | 442,708 | 260.04 ms | 851.2 | 4,540 |
| 16 independent replicas | 47,232 | 1,770,832 | 1,039.31 ms | 851.9 | 18,160 |
| RTX 3050 #0 | — | — | Not measured | — | — |
| RTX 3050 #1 | — | — | Not measured | — | — |

No NVIDIA hardware or nvcc was present in the development environment. The
CUDA implementation is prepared but **has not been compiled or run on a GPU**.
CPU mode compiled and ran; six independent tests cover the reference model,
replication/OpenMP, no stimulus, invalid input, archive integrity and failure on
unsupported CUDA. The Python plot independently matches the full CPU model
state digest `d000b8d119726734` and 1,135 spikes for the actual matrix.

## Model and next research gates

Incoming weighted spike sums are normalized by all incoming structural counts;
integer update: `u = floor(3 v / 4) + floor(384 × incoming / norm) + drive`,
spike when `u >= 256`, reset to 0; `drive=128` for the first 8 of 40 steps on
16 selected sensory neurons. One-step propagation delay; no physiological
units. GPU and CPU call the same per-neuron function on incoming CSR arrays;
fixed integers avoid floating-point atomic rounding differences. Each step
looks at every directed pair; this is a conventional sparse-graph research
baseline, not a true event-driven hardware emulator. Compare CPU reference
bit-for-bit (counts, final voltage, last spikes); the JSON digest is a convenient
cross-run check, not a cryptographic data signature.

Next: run the two real GPUs; compare speed and wall energy under a controlled
workload, then use an adult versioned FlyWire/MaleCNS dataset and a published
signed LIF model (e.g. [Shiu et al.](https://www.nature.com/articles/s41586-024-07763-9))
with biological reference signals. For a useful electronics application,
compare event-based vs conventional thresholds on actual recorded RC540 RPM
or vibration data, preserving all raw data and independent safety functions.
No BTC mining claims. The fly has 0 BTC, but finally has real synapses.
