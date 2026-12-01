# Inventions 4639442 — corrected replication archive

Updated for the Reviewer 3 revision of 2026-11-30. The final reproduction step
is `python run_reviewer3_revision.py`; it can also be run directly against the
supplied original result files. The original primary prediction CSVs are retained.

## Reviewer 3 additions

- `run_reviewer3_revision.py`: independent Blind168 detector null, every phase
  0–167, matched against the same PH issue-time triggers at 24/48/168-hour windows;
  persistence boundary errors; validation-selection replay; Figure 3; CPU proxy.
- `results/reviewer3_revision_summary.json`: strict JSON summary of all additions.
- `results/reviewer3_blind168_detection_by_seed_phase.csv` and
  `results/reviewer3_blind168_detection_summary.csv`: counts, precision, recall,
  and delays. All phase choices are supplied, with phase 0 as a fixed reference.
  The primary 20-boundary denominator follows the original diagnostic; the final
  boundary lies beyond the final monitor issue. The companion
  `results/reviewer3_blind168_observable_switch_sensitivity.csv` uses the 19
  boundaries inside the monitored issue span. Both policies use the same span
  and replay warmup. These are trigger diagnostics, not forecasting policies.
- `results/reviewer3_selected_lambda_by_seed.csv` and
  `results/reviewer3_selected_lambda_summary.csv`: exact original 20-seed gates,
  verified by validation-only replay; `replayed_lambda` and differences exported.
- `results/reviewer3_selected_baseline_hyperparameters.csv` and
  `results/reviewer3_validation_replay_verification.csv`: exact gate, learning
  rate and mixture selections; original/replay test RMSE differences. Test data
  do not select parameters. Zero learning rate was selected on ETTh1/ETTh2/ETTm1;
  ETT-switch instead uses 0.00005 and only rounds to the Ridge RMSE at 3 decimals.
- `results/reviewer3_primary_PH_counts.csv`: counts on all five datasets; ordinary
  traces have no annotated changes, so these counts are not false-positive rates.
- `results/reviewer3_boundary_metrics_by_seed.csv` and
  `results/reviewer3_boundary_summary.csv`: persistence added for both boundary
  datasets, all three windows, and the five sensitivity seeds.
- `figures/controlled_drift_rmse_round4.png` and `.pdf`: all eight Table 3 models;
  `results/reviewer3_figure3_source.csv` is the exact plot data. Primary RPA and
  controls use their existing 20-seed tables; deterministic baselines have zero
  seed SD. The separate five-seed exploratory component table is not this figure.
- `results/reviewer3_runtime_benchmark.csv`: remeasured 2026-11-30 on an Intel
  Core i5-13400F (10 physical/16 logical cores), with BLAS/OMP/MKL threads set to 1.
  The original benchmark CPU was not recorded and cannot be retrospectively
  attributed; its table is retained as
  `results/reviewer3_runtime_benchmark_original_hardware_unrecorded.csv`.
  Timings are CPU software proxies; rerunning replaces them with the new host's
  measurements and provenance. Persistent float32 inventory remains 85.472656 KiB.

This release accompanies the R2 revision. Each forecast uses a 24-hour lookback and horizon. At both chronological boundaries, the preceding 24 window starts are omitted so that all training and calibration labels precede the next block's first forecast. Forecast errors use target times. Detector events use issue times. Each trigger can match at most one labeled onset in the 168-hour window.

## Reproduce

From the extracted Supplementary_Data_and_Code directory, use Python 3.12 and run the following commands in order. Set OPENBLAS_NUM_THREADS, MKL_NUM_THREADS and OMP_NUM_THREADS to 1 for the single-thread configuration. The supplied results can be inspected without rerunning the scripts.

    python -m pip install -r requirements.txt
    python reproduce.py

## Files

The three public ETT CSVs are from the ETDataset/Informer project (https://github.com/zhouhaoyi/ETDataset). Please cite the original dataset and Informer paper. The scripts construct ETT-switch and the synthetic traces locally. Results and figures are in their respective subdirectories. The all_triggers tables retain event times for independent rematching. For the irregular-drift comparisons, use followup_original_budget_schedule_contrasts.csv and followup_natural_schedule_contrasts.csv in results. Each comparison averages 20 model seeds within each of five schedules with the same underlying noise realization. Timing benchmarks depend on hardware and environment.

SHA256SUMS.txt records the SHA-256 digest of each supplied file other than the checksum list itself. Re-execution writes results and figures in place; use a separate extracted copy for reproduction.

