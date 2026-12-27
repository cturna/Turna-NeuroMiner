# Turna NeuroMiner v0.1.0

**CT Engineering · Biological Computing Research**

A self-contained browser experiment for comparing conventional CPU double-SHA-256 proof-of-work with a synthetic spiking-neural gate. No dependencies, installation, accounts, API keys, wallet or mining pool.

## Quick start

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

## Architecture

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

## Validation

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

## Future work

- Import an attributed subset of the [MaleCNS connectome](https://male-cns.janelia.org/download/) (CC BY) instead of the synthetic network.
- Add a separately validated sparse GPU neural simulation for CUDA-capable devices.
- Measure power and energy with actual hardware instrumentation, report J/hash with uncertainty.
- Separate a research simulation from any future real mining integration.

## Türkçe

Bu ilk sürüm 64 yapay nöronun SHA-256d hesaplamasını ne zaman başlatacağını
belirlediği basit bir deneydir. Hesaplamayı nöronlar değil CPU gerçekleştirir.
Gerçek Bitcoin madenciliği, cüzdan, havuz veya CUDA yoktur. İki modu aynı süre ve
zorlukta çalıştırarak hızlarını karşılaştırabilirsin. Enerji verimliliği bu
sürümde ölçülmez.

## References

- [Google Research: mapping the complete male fruit fly brain](https://research.google/blog/a-connectomics-milestone-mapping-the-complete-male-fruit-fly-brain/)
- [MaleCNS dataset](https://male-cns.janelia.org/)
