import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


@pytest.fixture(scope="session")
def pipeline(tmp_path_factory):
    """Run the real extraction once on puzzle.gds and share the results."""
    work = tmp_path_factory.mktemp("pipeline")
    shutil.copy(ROOT / "puzzle.gds", work)
    logs = {}
    for script, arg in (("gds_flatten.py", "puzzle.gds"),
                        ("gds_netlist.py", "puzzle_flat.pkl")):
        done = subprocess.run([sys.executable, str(ROOT / script), arg],
                              cwd=work, capture_output=True, text=True)
        assert done.returncode == 0, done.stderr
        logs[script] = done.stdout
    return work, logs
