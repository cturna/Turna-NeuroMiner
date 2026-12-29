<p align="center">
  <img src="assets/neurominer-cover.png" alt="Turna NeuroMiner science-fiction concept: a cybernetic fruit fly with glowing neural connections" width="100%">
</p>

<h1 align="center">🧠 Turna NeuroMiner</h1>

<p align="center"><strong>CT Engineering · Independent Hobby Research Lab</strong><br>
<em>Curiosity is the protocol. Science is the adventure.</em></p>

<p align="center">
  <img alt="Version 0.3.0" src="https://img.shields.io/badge/version-v0.3.0-8d70e8?style=flat-square">
  <img alt="Experiment offline" src="https://img.shields.io/badge/experiment-offline-a3e635?style=flat-square">
  <img alt="41 checks passed in local smoke test" src="https://img.shields.io/badge/local%20checks-41%20passed-2ea44f?style=flat-square">
  <img alt="Bitcoin mined 0" src="https://img.shields.io/badge/BTC%20mined-0-f7931a?style=flat-square">
</p>

## 🚀 Why are we doing this?

What happens when neuroscience meets cryptography on an electronics engineer's workbench?

**Turna NeuroMiner** is a curiosity-driven, independent hobby project. We enjoy exploring emerging technology, learning how it works, and building small experiments instead of just reading headlines. The objective is to learn, measure, challenge assumptions and keep up with technology — not to promise a new way to get rich.

Our inspiration is the open fruit-fly connectome research. Our first experiment compares conventional CPU double-SHA-256 proof-of-work with a synthetic spiking-neural gate, in a self-contained browser application. No dependencies, accounts, API keys, wallet or mining pool.

> **No Lambo. Just lab coats.** 🔬

![Science-fiction concept art of a curious fruit fly investigating a glowing neural network on a futuristic electronics bench](assets/neuro-lab.png)

*AI-generated concept art for the lab aesthetic — not a photograph of experimental hardware, a real neural topology, or proof of biological mining.*

## 🛰️ Mission control

| Experiment | Status |
|---|---|
| Offline CPU SHA-256d | ✅ Implemented |
| Synthetic 64-neuron LIF-style gate | ✅ Implemented |
| Live metrics and JSON export | ✅ Implemented |
| Bitcoin genesis hash validation | ✅ Verified |
| RC540 event-preview experiment | ✅ Software test, synthetic input |
| Connectome import + live neural visualization | ✅ Fixture-tested; real larval matrix processed |
| Native CPU/CUDA structural simulation | ✅ CPU measured; CUDA prepared, GPU test pending |
| Instrumented energy measurement | 🧪 Planned |
| Real BTC mining / earnings | 🚫 Not implemented |

## ₿ Bitcoin corner

- **0 BTC mined. 41 checks passed. Infinite curiosity.** (Well, limited by the coffee supply.)
- Our fly does not HODL; it spikes.
- The only thing we are mining today is knowledge.
- To the moon? First, let's get the test bench working. 🌕

## 🧬 v0.3 — real biological data & CUDA performance

Actual **Drosophila larval EM-reconstructed connectivity** from [Winding et al., Science 2023](https://doi.org/10.1126/science.add9330). The paper describes 3,016 neurons / 548,000 synapses; the specific all-all matrix used here has **2,952 neurons, 110,677 directed pairs and 352,611 summed synapse counts**. We downloaded the real supplementary archive, checked SHA-256, and preserved original neuron IDs. The network layout/activation model is not validated biological physiology.

![Real Drosophila adjacency, outgoing degree distribution, simulated spike raster, and measured CPU throughput](assets/real-connectome.png)

| Native benchmark · 500 steps, 5 repeats | Nodes | Median | Million edge checks/s |
|---|---:|---:|---:|
| Actual larval matrix, one CPU thread | 2,952 | 59.25 ms | 934.0 |
| 4 independent copies | 11,808 | 260.04 ms | 851.2 |
| 16 independent copies | 47,232 | 1,039.31 ms | 851.9 |
| RTX 3050 #0 / #1 | — | Not measured | — |

CPU: virtualized AMD EPYC 9V74, one thread; native C++ and independent SciPy reference matched exactly (1,135 modeled spikes). Larger loads replicate the same topology, not larger biological brains. No CUDA device/toolkit in the development environment, so no fabricated GPU performance numbers. The native CUDA benchmark shares the same integer model and checks every output against the CPU reference. It can run each RTX 3050 separately or independent jobs simultaneously.

[**Run on our dual RTX 3050 Ubuntu server**](benchmark/README.md) · [Measured JSON](benchmark/results/larva-cpu-report.json) · [Dataset provenance](benchmark/results/larva-dataset.json)

The original dataset is acquired locally (checksum-pinned). The converter also generates a 128-node real structural subgraph to load in the live NeuroLab. Zero Bitcoin mined: the fly gets research funding in coffee, not crypto. ☕

## 🧠 v0.2 — interactive NeuroLab

[**Open NeuroLab**](lab/neuro-lab.html) locally after downloading this repository.
The original [SHA-256d experiment](index.html) remains available separately.

![Actual deterministic neural simulation output — schematic topology, spike raster, membrane state, population activity](assets/neural-dynamics.png)

| Synthetic experiment | Measured software output |
|---|---:|
| Nodes | 96 |
| Directed connections | 480 |
| Simulated steps | 1,000 |
| Total spikes | 12,129 |
| Unique spiking nodes | 96 / 96 |

Click a neuron on the graph to choose the stimulus target. Run, pause, step,
reset, change the input strength/speed, or import a local JSON graph.
The four live plots make it possible to see the propagation and compare
activity, rather than staring at hash numbers. The layout and membrane state
are illustrative, not anatomical or physiologically calibrated.

The new [connectome importer](connectome/README.md) reads local CSV, gzip CSV
and Feather data, selects a bounded directed subgraph and records original
IDs, source, checksum and selection bounds. It passed nine synthetic
fixture tests, including PyArrow Feather. Real MaleCNS data has **not** been
downloaded or validated yet. The [official weighted graph](https://male-cns.janelia.org/download/)
is about 1.1 GB; it is available under CC BY. Imported structural counts do
not determine excitatory/inhibitory physiology.

[NeuroLab user guide and reproduction](lab/README.md) ·
[Synthetic run summary](lab/synthetic_summary.json)

## 🧬 Science behind the experiment

| Research | What actually exists |
|---|---|
| [FlyWire, 2024](https://join.flywire.ai/) | 139,255 proofread neurons and 50M+ synapses from an adult female fruit fly |
| [Shiu et al., Nature, 2024](https://www.nature.com/articles/s41586-024-07763-9) | A connectome-based LIF model used to study real feeding and grooming circuits |
| [MaleCNS, 2026](https://research.google/pubs/sexual-dimorphism-in-the-complete-connectome-of-the-drosophila-male-central-nervous-system/) | 166,691 annotated neurons across an adult male central nervous system |
| [Brainoware, 2023](https://www.nature.com/articles/s41928-023-01069-w) | Experimental biological reservoir computing, not cryptocurrency mining |
| [Event-based vibration monitoring, IEEE, 2021](https://doi.org/10.1109/AICAS51828.2021.9458403) | A research prototype for machine signal analysis using spiking neural networks |

We have a [research notebook](docs/RESEARCH.md) with original papers,
official dataset sizes, model choices, and what is established versus
speculative. HashFly's reported biological efficiency is a hypothesis,
not independently measured biological mining performance.

## 🔧 Mission one: make it useful on our workbench

The **RC540 Motor Dyno telemetry pilot** tests whether event-aware sampling
can keep important RPM transitions for visualization while sending fewer
preview points. It is an offline, read-only experiment: raw records remain
intact, and neither the motor nor any safety system is controlled.

![Reproducible RPM event-retention benchmark](assets/dyno-benchmark.png)

| Selector | Mean preview sample reduction | Event windows ≥90% retained | Missing samples kept |
|---|---:|---:|---:|
| Periodic 4 Hz | 79.58% | 6/18 | 30/30 |
| Budget-matched conventional delta | 78.69% | 18/18 | 30/30 |
| LIF-inspired | 79.47% | 18/18 | 30/30 |

**Actual software results, synthetic RPM input.** Three runs of 2,400
samples, same event pattern, different noise seeds, separate threshold
calibration seed. Both event methods performed well; we cannot claim
general superiority for the neural approach. Thirteen Python unit tests now pass, including the new annotated CSV replay tool.

The v0.2 replay accepts independent annotation windows and exports a capture plot; raw records are unchanged.

[Run the pilot yourself](experiments/dyno/README.md) ·
[Benchmark JSON](experiments/dyno/budget_matched_results.json) ·
[Safe real-world follow-up](docs/ROADMAP.md#next-real-bench-test-no-rotating-motor-required)

## ⚡ Quick start

1. Download/open `index.html` in a recent Chrome, Firefox or Edge browser.
2. Select **Neural-gated CPU** or **CPU baseline**.
3. Choose 2–5 leading hexadecimal zeros and the run duration.
4. Click **Start experiment**; inspect measured hashes/s, demo matches, neural activity, and the lowest hash.
5. Export JSON after completion. Repeat in the other mode with the same settings for comparison.

If your browser restricts local Blob workers, serve the directory on localhost:

```sh
python3 -m http.server 8080 --bind 127.0.0.1
```

Open http://127.0.0.1:8080. Hashing starts only after clicking Start, uses one worker, stops at timeout or when the tab is hidden, and has no network connection. The app does not fetch the research dataset.

## ⚙️ Experimental architecture

```mermaid
flowchart LR
  A[Fixed 80-byte demo header] --> B[Little-endian nonce]
  B --> C[CPU SHA-256d]
  D[64 synthetic LIF neurons] --> E{8 or more spikes?}
  E -->|Neural-gated mode| C
  C --> F[Leading zero check]
  F --> G[Measured metrics and JSON]
```

Baseline mode runs 16 hashes per iteration without calling the neural model.
Neural mode runs a deterministic 64-neuron leaky-integrate-and-fire-style
network with three incoming links per neuron; it permits a batch of 16 hashes
when at least eight neurons spike. Both modes use the same fixed mock header
and sequential 32-bit nonces. Bitcoin-style byte order is used when displaying
and comparing the digest. The leading hexadecimal zero threshold is a
deliberately simplified target, with an approximate match probability of
16^-d for d zeros. The mock header is not a valid Bitcoin mining job.

The neural network is synthetic, not a reconstruction of a fly connectome.
The neurons do not perform SHA-256 themselves, and the gate cannot predict
valid hashes or improve their probability. This is not a GPU benchmark, real
biological computing or a claim of improved energy efficiency. Actual
performance varies across machines, browsers and thermal state.

## 🔬 Validation

Run with Node.js 20+ (no npm install):

```sh
node test.mjs
```

The dependency-free tests compare the SHA-256 implementation with Node's native
crypto across input sizes (including padding boundaries), reproduce the known
Bitcoin genesis block hash, verify nonce byte order, check the synthetic gate,
and execute both worker modes with real hashing.

A short local Node worker trial on 2026-12-27 returned:

| Mode | Hashes | Approximate H/s | Demo matches (2 zeros) |
|---|---:|---:|---:|
| CPU baseline | 34,192 | 68,377 | 158 |
| Neural-gated CPU | 31,984 | 63,965 | 146 |

41 checks passed. These were approximately 0.5-second smoke tests on the
development environment, not stable performance measurements or browser/GPU
benchmarks.

## 🧪 Future missions

| Release | Mission |
|---|---|
| v0.2 | Loader and viewer implemented |
| v0.3 | Real larval structural data, native CPU benchmark, CUDA backend (GPU validation pending) |
| v0.4 | Actual RTX 3050 measurements; adult FlyWire/MaleCNS and published physiological LIF reproduction |
| v0.5 | Proper matched controls, repeated benchmarks and actual power measurements |
| v0.6 | Optional bit-exact spiking-logic research — truth tables first |

[Full engineering roadmap](docs/ROADMAP.md), including test gates and a
read-only practical application in Motor Dyno, BatteryLAB and CNC Studio.

## 🇹🇷 Türkçe — Neden yapıyoruz?

Meraktan, hobi olarak ve teknolojiden geri kalmamak için araştırıyoruz. Burada amaç kolay para kazanmak değil; yeni teknolojileri öğrenmek, denemek ve gerçek ölçümlerle anlamak. Sinekten Bitcoin çıkarmak şimdilik bilim kurgu, ama testlerden geçmek gerçek! 😄

Bu ilk sürüm 64 yapay nöronun SHA-256d hesaplamasını ne zaman başlatacağını
belirlediği basit bir deneydir. Hesaplamayı nöronlar değil CPU gerçekleştirir.
Tarayıcıdaki deneyde gerçek Bitcoin madenciliği, cüzdan, havuz veya CUDA yoktur. İki modu aynı süre ve
zorlukta çalıştırarak hızlarını karşılaştırabilirsin. Enerji verimliliği bu
sürümde ölçülmez. v0.2 ile nöron ağı, spike raster, membran durumu ve
popülasyon aktivitesi canlı grafiklerde görülebilir. Gerçek bağlantı verisi
için yerel CSV/Feather yükleyici hazır. v0.3 ile gerçek larva bağlantı matrisi işlendi ve CPU testi yapıldı; CUDA çekirdeği hazır fakat GPU testi henüz yapılmadı. Biyolojik dinamikler doğrulanmış değildir.

Motor Dyno için 20 Hz RPM olay-seçici prototipinde üç sentetik gürültü
koşulunda %79,47 önizleme örneği azaltımı ve 18/18 olay penceresi korunumu
elde edildi. Klasik delta yöntemi de 18/18 sonucuna ulaştı. Gerçek motor veya
sensör ölçümü henüz yapılmadı; önce sinyal jeneratörü ile güvenli, düşük enerjili
tekrar oynatma verisi alınacak. Ham kayıtlar asla atılmayacak.

## 📚 Research references

- [Google Research: mapping the complete male fruit fly brain](https://research.google/blog/a-connectomics-milestone-mapping-the-complete-male-fruit-fly-brain/)
- [MaleCNS dataset](https://male-cns.janelia.org/)

---

<p align="center"><em>Experiment. Measure. Learn. Repeat.</em><br>Made for curious minds, by CT Engineering. 🧠 ⚡</p>
