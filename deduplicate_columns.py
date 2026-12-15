"""Remove only exact duplicate columns from a CSV, keeping the first copy."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path


DEFAULT_INPUT = Path("data/raw/nsch_2023_ml_ready_full.csv")
DEFAULT_OUTPUT = Path("data/interim/nsch_2023_unique_columns.csv")


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def deduplicate(source: Path, destination: Path) -> dict:
    with source.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader)
        rows = list(reader)

    if len(header) != len(set(header)):
        raise ValueError("Source has duplicate column names; resolve those first")
    if any(len(row) != len(header) for row in rows):
        raise ValueError("Source contains a row with an unexpected column count")

    values_to_first: dict[tuple[str, ...], int] = {}
    kept_indices: list[int] = []
    duplicates: list[dict[str, object]] = []
    for index, values in enumerate(zip(*rows)):
        signature = tuple(values)
        first = values_to_first.get(signature)
        if first is None:
            values_to_first[signature] = index
            kept_indices.append(index)
        else:
            duplicates.append({
                "removed_column": header[index],
                "kept_column": header[first],
                "removed_position": index + 1,
                "kept_position": first + 1,
            })

    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow([header[index] for index in kept_indices])
        writer.writerows([[row[index] for index in kept_indices] for row in rows])

    mapping_path = destination.with_name("exact_duplicate_columns.csv")
    with mapping_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=[
            "removed_column", "kept_column", "removed_position", "kept_position"
        ])
        writer.writeheader()
        writer.writerows(duplicates)

    summary = {
        "source": str(source),
        "source_sha256": file_sha256(source),
        "output": str(destination),
        "output_sha256": file_sha256(destination),
        "rows": len(rows),
        "original_columns": len(header),
        "kept_columns": len(kept_indices),
        "removed_exact_duplicates": len(duplicates),
        "mapping": str(mapping_path),
        "rule": "Columns were compared as original CSV cell strings across all rows; first occurrence was kept.",
    }
    destination.with_name("deduplication_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    print(json.dumps(deduplicate(args.input, args.output), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
