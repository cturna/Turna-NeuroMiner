# RC540 RPM telemetry — offline event preview

An independent prototype for the Motor Dyno plotting/reporting workflow.
It does not replace acquisition, raw logging, calibration, alarms or safety.

## Reproduce the trials

From this directory (Python 3.10+; no pip install for tests):

```bash
python3 -m unittest -v
python3 event_logger.py --out result-new.json
python3 benchmark.py --out matched-new.json
```

The two checked-in JSON files are the actual outputs from the deterministic
synthetic tests. The secondary benchmark matches the delta threshold using
calibration seed 41, then evaluates both methods on noise seeds 42–44
with the same event patterns. Nine Python unit tests passed.

## Replay a real capture

CSV format: `t_s,rpm`. Times must increase and RPM must be finite,
nonnegative or blank (invalid). Store the raw capture separately.
Example standalone replay:

```bash
python3 event_logger.py --csv my_run.csv --out my_run_preview.json --export-prefix my_run_preview
```

The optional CSV exports are copies: raw, periodic, delta and LIF preview.
No files are sent anywhere. Output files must not already exist. On arbitrary
input these are unlabelled selection statistics, not event recall claims;
annotate real event intervals independently before assessing coverage.

For the reproducible synthetic plot (requires optional matplotlib):

```bash
python3 plot_results.py --out ../../assets/dyno-benchmark.png
```

![Actual generated benchmark plot using synthetic RPM input](../../assets/dyno-benchmark.png)

The initial matched test retained about 20.5% of samples with LIF and
21.3% with matched conventional delta. Both met the event-window criterion
on all 18 synthetic windows. The real Motor Dyno hardware has not been tested.

See the [mission plan](../../docs/ROADMAP.md) for a safe next bench task.

## v0.2: annotated replay with a capture plot

Use `replay_capture.py` for a capture from the future pulse-only RC540 test
or a CSV replay. It uses 4 Hz periodic, adjustable delta and LIF-inspired
preview modes and can produce a PNG showing the raw signal, retained
samples, missing-input flags and sample-retention bars.

Optional event labels are a separate JSON array (example only):

```json
[
  {"name":"scope-confirmed frequency ramp","start_s":2.1,"end_s":3.4},
  {"name":"scope-confirmed disconnect","start_s":9.2,"end_s":9.7}
]
```

```bash
python3 replay_capture.py --csv my_run.csv --annotations labels.json \
  --out replay-result.json --plot replay-result.png
```

Omit `--annotations` when you have no independent event labels. No event
coverage metric is then produced. Plotting needs optional matplotlib.
The default 125 RPM delta threshold came from the earlier **synthetic**
calibration trial and is not a calibrated physical limit. Use
`--delta-threshold` after separate calibration and compare both methods
at comparable budgets. None of these selectors operates safety controls
or alters the measurement stream.
