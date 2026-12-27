"""Record what produced the files in a results folder."""

from __future__ import annotations

import hashlib
import json
import platform
import subprocess
from importlib.metadata import version
from pathlib import Path

from build_strict_feature_manifest import DATA
from flourish import CONTRACT_VERSION, ROOT


LIBRARIES = ("numpy", "pandas", "scikit-learn", "scipy")


def _commit() -> str | None:
    """Return the current commit, or None if the code is not in a Git checkout."""
    try:
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True)
    except FileNotFoundError:
        return None
    return head.stdout.strip() if head.returncode == 0 else None


def write_run_info(results_dir: str | Path, seed: int) -> Path:
    """Write run_info.json into results_dir and return its path."""
    info = {
        "data_sha256": hashlib.sha256(DATA.read_bytes()).hexdigest(),
        "contract_version": CONTRACT_VERSION,
        "commit": _commit(),
        "seed": seed,
        "versions": {"python": platform.python_version()} | {name: version(name) for name in LIBRARIES},
    }
    path = Path(results_dir) / "run_info.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    return path
