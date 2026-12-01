"""Rebuild forecasts, diagnostics, and figures from the three sibling ETT files."""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

if __name__ == "__main__":
    environment = os.environ.copy()
    for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS",
                "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        environment[key] = "1"
    environment.update(MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1")
    for script in ("run_experiment.py", "run_reviewer2_controls.py",
                   "run_reviewer3_analyses.py", "augment_reviewer3_summary.py",
                   "run_reviewer2_round2_irregular.py", "run_followup.py", "verify_temporal_protocol.py",
                   "run_reviewer3_revision.py"):
        subprocess.run([sys.executable, script], cwd=ROOT, env=environment, check=True)
