# Research notebook — 2026-12-28

A hobby research survey, not a claim of biological mining. Links below point to
original papers, official datasets or project documentation. No external
research code or data was copied into this repository.

## What already exists in science

| Study / technology | Established result | Relevance to NeuroMiner |
|---|---|---|
| [FlyWire consortium, adult female Drosophila connectome (2024)](https://join.flywire.ai/) | 139,255 proofread neurons and more than 50 million synapses mapped | A measured connectivity graph, not a running mind |
| [Shiu et al., Nature 634, 210–219 (2024)](https://www.nature.com/articles/s41586-024-07763-9) | Whole-brain leaky integrate-and-fire model used connectivity and predicted neurotransmitters to model feeding/grooming; a subset of predictions was biologically tested | Reproduce an existing sensory-to-motor experiment before adapting a model; [research code](https://github.com/philshiu/Drosophila_brain_model) |
| [Berg et al., Cell (2026)](https://research.google/pubs/sexual-dimorphism-in-the-complete-connectome-of-the-drosophila-male-central-nervous-system/) | 166,691 annotated neurons across an adult male brain and ventral nerve cord, 11,691 types; the [official MaleCNS v1.0 data](https://male-cns.janelia.org/) are available | Import a versioned subset, then scale only after validation. The paper's count is not necessarily the count in any filtered graph |
| [Cai et al., Nature Electronics (2023), Brainoware](https://www.nature.com/articles/s41928-023-01069-w) | Living brain-organoid reservoir computing demonstrated speech classification and nonlinear prediction | Evidence for specialized biological computing; not evidence for arbitrary cryptographic hashing |
| [Kagan et al., Neuron (2022), DishBrain](https://pubmed.ncbi.nlm.nih.gov/36228614/) | Cultured neuronal activity adapted during a closed-loop simulated game | In-vitro research requiring specialist facilities, ethical review and biological expertise; not part of this hobby project |
| [Intel Hala Point / Loihi 2](https://www.intel.com/content/www/us/en/newsroom/news/intel-builds-worlds-largest-neuromorphic-system.html) | Large-scale event-driven spiking research hardware | Reference technology, not a device we own, and its AI efficiency numbers are not SHA-256 benchmarks |
| [Miskowicz, Sensors (2007), integral event sampling](https://doi.org/10.3390/s7010016) | Mathematical comparison of time-triggered and event-triggered sampling strategies | Engineering motivation for our telemetry preview; compare against conventional delta sampling |
| [Online Detection of Vibration Anomalies Using Balanced Spiking Neural Networks, IEEE AICAS 2021](https://doi.org/10.1109/AICAS51828.2021.9458403) | A reported neuromorphic vibration-monitoring pipeline and hardware proof of concept | Motivation for future non-safety-critical sensor diagnostics; does not validate our RPM pilot |

### The Bitcoin question

FutureBit's 2026 HashFly browser experiment is described in
[Decrypt's coverage](https://decrypt.co/378836) and
[Tom's Hardware's report](https://www.tomshardware.com/tech-industry/cryptomining/googles-simulated-fruit-fly-brain-mines-bitcoin-in-web-browser-proof-of-concept-futurebit-says-real-organic-neuron-miner-could-have-10x-the-efficiency-of-the-best-silicon-3nm-asics).
The advertised approximately 1 W/TH/s is a hypothetical biological extrapolation,
not a demonstrated mining system or independently measured biological hashrate.

Bitcoin double-hashes an 80-byte serialized block header; the hash must be
at most the encoded proof-of-work target. See the [Bitcoin developer reference](https://developer.bitcoin.org/reference/block_chain.html)
and the [NIST SHA-256 specification](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.180-4.pdf).

The v0.1.0 experiment uses a mock header and an easier leading-hex-zero
target. Its digital neural gate controls **when** CPU hashing happens,
not the hash output. For a uniform random hash the chance of d leading
hex zeros is 16^(-d). Gating alone cannot make correct hashes more likely
per attempt. We will not claim any neural advantage without matched controls.

## Real dataset acquisition

**v0.3 update:** Winding et al. (2023) larval supplementary matrix was actually downloaded, checksum-verified and simulated structurally. See [bench and provenance](../benchmark/README.md). This is separate from the adult datasets below and is not calibrated physiology.

[Official MaleCNS downloads](https://male-cns.janelia.org/download/) (CC BY)
describe these v1.0 files:

| File | Published download size |
|---|---:|
| body-annotations-male-cns-v1.0-minconf-0.5.feather | 13 MB |
| body-neurotransmitters-male-cns-v1.0.feather | 42 MB |
| connectome-weights-male-cns-v1.0-minconf-0.5.feather | 1.1 GB |

The adult MaleCNS import remains **planned**; no adult dataset has been validated by Turna NeuroMiner yet. Use a small, reproducible induced circuit
rather than loading the full image volumes. Preserve neuron IDs, source version,
file SHA-256, directed connection counts, annotations, source URL and CC BY
attribution. Validate schema and distinguish missing/predicted transmitter
properties from known measurements. A structural map alone cannot supply
all physiological dynamics, parameters or learning behavior.

For reproducible functional modeling, start with the published Shiu model and
its matching FlyWire dataset, not by blindly reusing its parameters on a
different MaleCNS circuit.

## Implementation candidates

The v0.3 native C++/CUDA shared fixed-point CSR kernel is implemented. CPU mode has been measured, GPU compilation and physical testing remain pending.

- [Brian2CUDA](https://github.com/brian-team/brian2cuda) (Python/C++/CUDA) for GPU
  spiking simulation; check installed CUDA/driver and license compatibility.
- [GeNN](https://github.com/genn-team/genn) for compiled GPU neural simulation.
- Python + PyArrow/SciPy for typed graph import, sparse storage, validation
  and a CPU reference. Only introduce dependencies in that separate research backend.
- [NVIDIA nvidia-smi](https://docs.nvidia.com/deploy/nvidia-smi/index.html) for
  reported GPU utilization and power. These are device readings, not wall power.
- For real physical power measurement use an appropriate calibrated external
  power meter at the defined system boundary; integrate power over time,
  log idle and load, and report hashes/s, joules/hash and uncertainty.

Biological hardware, cultured cells, and a production Bitcoin miner are
out of scope. The useful engineering path is event-driven sensing and
reproducible experiments.

