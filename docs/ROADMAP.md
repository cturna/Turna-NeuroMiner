# Mission plan — from curiosity to useful experiments

Status: 2026-12-29. This is a staged research roadmap, not a delivery guarantee.

| Milestone | What we will build | Evidence / acceptance gate |
|---|---|---|
| v0.1.0 | Browser SHA-256d proof-of-work demo and synthetic 64-neuron gate | 41 automated checks; no mining network |
| v0.1 research pilot | Offline RC540 RPM event preview | Reproducible 20 Hz synthetic test, conventional baselines, CSV replay; no equipment control |
| v0.2 | Bounded local CSV/Feather importer, interactive NeuroLab and plotted deterministic run (implemented) | Fixture tests pass; full official dataset and biological dynamics validation remain pending |
| v0.3 | Real larval connectome matrix, native C++/CUDA CSR benchmark | CPU baseline measured and independent model match; CUDA source implemented, not compiled or measured |
| v0.4 | Measure RTX 3050s; reproduce published sensorimotor model on matching adult FlyWire data | Exact CPU/GPU comparison; runtime and energy, signed physiological model and reference signals; independent 6 GB devices |
| v0.5 | Proper benchmark harness for CPU SHA-256d, always-on and gate controls; wall-power logging | Same headers, nonce sets and duration; fixed/delta/random gate controls with matched budgets; repeated warm and cold runs; report median and spread, J/hash and boundary |
| v0.6 | Optional digital spiking-logic research | Start with XOR, AND, full adder truth tables; bit-exact reference vectors before exploring a larger hash circuit; separate research from practical deployment |

## v0.3 implementation evidence

- Winding et al. (2023) actual supplementary larval matrix: 2,952 IDs, 110,677 directed pairs, 352,611 summed synapse counts.
- Native CPU: 500 steps / median 59.25 ms, independent SciPy result exactly matches C++ digest and 1,135 artificial spikes.
- Native CUDA shared kernel and dual-device runner prepared; no GPU or nvcc here. [Reproduction and actual results](../benchmark/README.md).
- Next: run RTX 3050 benchmark, record device power and compare with CPU; then acquire adult versioned data and validate functional model.

## v0.2 implementation evidence

- Interactive schematic topology, spike raster, normalized membrane state and
  population activity: [NeuroLab](../lab/README.md).
- 96 synthetic nodes, 480 directed edges, 12,129 spikes in 1,000 steps,
  all 96 active at least once; zero drive control remains silent.
- [Connectome import](../connectome/README.md): 9 tests pass including
  Feather v2, large string IDs, aggregation and truncation metadata.
- RC540 [annotated CSV replay](../experiments/dyno/README.md) adds four tests
  and a reproducible optional capture PNG.
- Real browser layout validation blocked by unavailable Chromium; mock DOM
  interaction contract and JavaScript simulation tests passed.

Next gate: run the bounded importer on the actual official local MaleCNS
edge file with verified schema and source provenance. Do not label its
structural visualization a biologically calibrated brain simulation.

## Practical pilot: RC540 Motor Dyno

The dyno project describes a 20 Hz USB acquisition reference, an RPM signal
generator/oscilloscope bench, and not-yet-validated physical RPM capture.
Therefore the first use is **read-only CSV playback/plot previews**, not motor
control or physical metrology. The model never changes hardware or discards
the original run. The separate RC540 repository is not modified by this pilot.

### What we tested right now

Implemented a dependency-free event-based selector for the existing 20 Hz
RPM telemetry concept. The LIF-inspired mode uses a leaky integrator to
accumulate changes, a spike threshold, and a context window around events.
No fabricating measured fields. Conventional alternatives use a regular
sampling interval or per-sample RPM delta.

The generator creates three holdout traces of 2,400 samples (120 seconds)
with different noise seeds, the same six annotated event types: acceleration,
deceleration, a one-sample impulse, oscillation, slow speed ramp and missing data.
The delta threshold is chosen on a separate synthetic calibration seed (41)
to approximately match LIF's retained-sample budget. See
[budget-matched output](../experiments/dyno/budget_matched_results.json).

| Method | Mean kept | Mean reduction | Event windows ≥90% retained | Missing samples kept |
|---|---:|---:|---:|---:|
| Periodic 4 Hz | 20.42% | 79.58% | 6/18 | 30/30 |
| Budget-matched delta | 21.31% | 78.69% | 18/18 | 30/30 |
| LIF-inspired | 20.53% | 79.47% | 18/18 | 30/30 |

**Result:** event-aware selection preserved substantially more of the
annotated event windows than periodic sampling for this synthetic pattern.
The matched conventional delta selector also covered all 18 windows, so
the experiment does not establish a general advantage for LIF. The
difference in retained sample count is small. This is an offline
sample-selection test, not storage compression, a physical energy test or
an anomaly-detection benchmark. Output sample reduction is NOT a guarantee
of equivalent reduction in bytes, bandwidth, power or latency.

### Next real bench test (no rotating motor required)

1. Use the existing, independently accepted RC540 low-energy pulse-only
   fixture with the signal generator and oscilloscope, no connected motor,
   ESC or LiPo. Confirm the electrical interface first. Do not use any
   unreviewed PCB or assume a voltage rating.
2. First validate optical pulse acquisition, timestamp consistency, PPR and
   stale-input behavior against scope evidence. For PPR=1, 10/100/900 Hz
   corresponds to 600/6,000/54,000 **indicated** RPM — electrical simulation
   values, not permitted mechanical running speeds.
3. Record a raw 20 Hz stream with timestamps, changing frequency, constant
   plateaus and deliberate signal disconnect/reconnect. Keep missing
   samples explicitly missing; never map them to zero speed.
4. Export or convert a copy to CSV columns `t_s,rpm` with blank RPM when
   invalid. Keep original raw file, scope references, firmware version and
   calibration details unchanged.
5. Replay the CSV with the offline selector. Annotate events independently,
   compare fixed-rate, delta and LIF preview at comparable sample budgets,
   and inspect missed transients. Only consider an opt-in Qt visualization
   overlay after it passes the real recordings.

### Deploy only after evidence

- Keep raw acquisition, calibration, alarms, emergency stop and independent
  safety mechanisms unchanged. This algorithm must never be in the
  protection/control path.
- Compare on real varied recordings and include noise, disconnect, timing
  jitter, different event patterns and dropped data.
- If a plain threshold or periodic preview is sufficient, use the simpler
  method. A neural method has to earn its complexity.

## Other potential projects

| Project | Possible read-only application | Before trusting it |
|---|---|---|
| BatteryLAB | Select charge/discharge telemetry windows near rapid voltage/temperature changes for report viewing | Real logs; preserve full safety and thermal records; never control heater/charging based on this |
| CT Engineering CNC Studio | Highlight changes in independently recorded spindle vibration/current and compare tool runs | Validated sensor mounting, sample rate, baseline and labelled events; separate from limit switches and homing |
| VisionLAB | Event-triggered frame review for offline inspection summaries | Full reference frames and camera timestamps; compare against ordinary motion/ROI thresholds |

The purpose is practical learning, not forcing neuromorphic algorithms into
every system. Any real deployment requires project-specific validation.

