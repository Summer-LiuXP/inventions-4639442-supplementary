"""Check the time splits, delayed model access, and reported event matching."""
import ast
import json
import platform
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import scipy
import sklearn
from threadpoolctl import threadpool_info
from run_experiment import load_dataset, run_one_dataset, LOOKBACK, HORIZON
from run_reviewer2_controls import prepare_split
from temporal_protocol import split_indices, trigger_records

RES = Path(__file__).resolve().parent / "results"


def audit_boundaries():
    rows = []
    for dataset, info in json.loads((RES/"summary.json").read_text()).items():
        n = info["n_samples"]
        tr, va, te = split_indices(n, HORIZON)
        assert [len(tr), len(va), len(te)] == [info[x+"_samples"] for x in ("train","validation","test")]
        assert np.array_equal(te, np.arange(int(.6*n)+int(.2*n), n))
        for before, indices, after, following in (("training",tr,"validation",va),("validation",va,"test",te)):
            end = int(indices[-1] + LOOKBACK + HORIZON - 1)
            start = int(following[0] + LOOKBACK - 1)
            assert end == start - 1
            rows.append(dict(dataset=dataset,previous_block=before,next_block=after,
                             last_eligible_target_row=end,first_next_issue_row=start,
                             omitted_window_starts=int(following[0]-indices[-1]-1)))
    pd.DataFrame(rows).to_csv(RES/"temporal_boundaries.csv",index=False)


def audit_future_labels():
    # Small excerpt retains the normal model entry point for every primary baseline.
    d = load_dataset("ETTh1")
    n = 1000
    for key in ("X", "X_raw_measured", "y", "y_last", "dates"):
        d[key] = d[key][:n].copy()
    d["df"] = d["df"].iloc[:n+LOOKBACK+HORIZON-1].copy()
    tr, va, te = split_indices(n, HORIZON)
    original = run_one_dataset(d,seeds=[42])
    perturbed = dict(d, y=d["y"].copy())
    # Both sets of purged labels and the first test target receive a large intervention.
    perturbed["y"][tr[-1]+1:va[0]] += 500
    perturbed["y"][va[-1]+1:te[0]] -= 500
    perturbed["y"][te[0]] += 500
    changed = run_one_dataset(perturbed,seeds=[42])
    before = original["predictions_seed42"].drop(columns=["dataset","date","y_true"])
    after = changed["predictions_seed42"][before.columns]
    np.testing.assert_array_equal(before.iloc[:HORIZON+1], after.iloc[:HORIZON+1])
    assert np.any(before.iloc[HORIZON+1:].to_numpy() != after.iloc[HORIZON+1:].to_numpy())
    # Perturb the raw OT tail after training cutoff, to test the independent MASE history limit.
    raw = d["df"].OT.to_numpy().copy()
    base = prepare_split(dict(d,raw_ot=raw))
    raw[tr[-1]+LOOKBACK+HORIZON:] += np.arange(len(raw[tr[-1]+LOOKBACK+HORIZON:]))
    altered = prepare_split(dict(perturbed,raw_ot=raw))
    assert base["mase_den"] == altered["mase_den"]
    np.testing.assert_array_equal(base["resid"][tr],altered["resid"][tr])
    return list(before.columns)


def rematch(triggers, events, keys):
    count = 0
    for key, switches in events.groupby(keys):
        mask = triggers.kind.eq("PH")
        for column, value in zip(keys, key):
            mask &= triggers[column].eq(value)
        subset = triggers[mask].sort_values("issue_row")
        assert (subset.forecast_target_row - subset.issue_row == HORIZON).all()
        available = list(subset.issue_row)
        for row in switches.sort_values("switch_row").itertuples():
            match = next((i for i in available if row.switch_row <= i < row.switch_row + 168), None)
            assert bool(row.detected) == (match is not None)
            if match is not None:
                assert row.detection_delay_hours == match-row.switch_row
                available.remove(match)
                count += 1
    return count


if __name__ == "__main__":
    audit_boundaries()
    models = audit_future_labels()
    fixed = pd.read_csv(RES/"reviewer3_all_triggers.csv")
    fixed_count = rematch(fixed[fixed.model=="AE-RPA combined"],
                          pd.read_csv(RES/"reviewer3_detection_events.csv"), ["dataset","seed"])
    irregular_count = rematch(pd.read_csv(RES/"reviewer2_round2_irregular_all_triggers.csv"),
                              pd.read_csv(RES/"reviewer2_round2_irregular_detection_events.csv"),
                              ["schedule_seed","model_seed","model"])
    env = dict(python=sys.version,platform=platform.platform(),numpy=np.__version__,pandas=pd.__version__,
               matplotlib=matplotlib.__version__,scipy=scipy.__version__,scikit_learn=sklearn.__version__,
               threadpools=threadpool_info(),verified_prefix_models=models,fixed_matches=fixed_count,
               irregular_matches_in_both_ph_policies=irregular_count)
    (RES/"temporal_verification.json").write_text(json.dumps(env,indent=2),encoding="utf8")
    print("Verified both split boundaries, nine forecast prefixes, MASE cutoff and both PH event tables.")
