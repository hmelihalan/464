"""Code shared by the three tracks. It is frozen together with contract/."""

from pathlib import Path

CONTRACT_VERSION = "1"

ROOT = Path(__file__).resolve().parent.parent
CONTRACT = ROOT / "contract"
STRATEGIES = ("S0", "S1", "S2", "S3")
TRACK_DIRS = {"a": "track_a_data", "b": "track_b_classification", "c": "track_c_clustering"}
