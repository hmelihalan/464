"""Numbers behind Table 1: what each strategy produces and what it writes into an NA cell.

    python -m track_a_data.code.strategy_summary

The preprocessors are fitted on all children here, only to describe them. In
every experiment they are fitted on the training folds.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from flourish import STRATEGIES
from flourish.strategies import CATEGORY_FEATURES, MISSING, make_preprocessor
from track_a_data.code.common import na_causes, read_xy, write_table
from track_a_data.code.dictionary import code_meanings


# The feature with the highest NA share. Code 0 means that the child never received the service.
EXAMPLE = "SpEdAge_23"


def build() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return the size of each strategy's output and the values written into EXAMPLE."""
    X, _, _ = read_xy()
    never = na_causes(EXAMPLE)["not_applicable"].to_numpy()
    codes = code_meanings().query("column == @EXAMPLE")
    meaning = dict(zip(codes["observed_value"], codes["meaning"])) | {"MISSING": "Own level, no answer is written"}
    outputs, example = [], []
    for strategy in STRATEGIES:
        preprocessor = make_preprocessor(strategy)
        encoded = preprocessor.fit_transform(X)
        outputs.append({"strategy": strategy, "output_columns": encoded.shape[1],
                        "nan_cells_left": int(np.isnan(encoded).sum())})
        fill = preprocessor.named_transformers_["category"][0]
        filled = fill.transform(X[CATEGORY_FEATURES])[:, CATEGORY_FEATURES.index(EXAMPLE)]
        for code, children in pd.Series(filled[never]).value_counts().sort_index().items():
            written = "MISSING" if code == MISSING else str(int(code))
            example.append({"strategy": strategy, "column": EXAMPLE, "written_code": written,
                            "meaning": meaning[written], "children": int(children)})
    return pd.DataFrame(outputs), pd.DataFrame(example)


def main() -> None:
    outputs, example = build()
    write_table(outputs, "strategy_outputs.csv")
    print(outputs.to_string(index=False))
    write_table(example, "fill_example.csv")
    print(example.to_string(index=False))


if __name__ == "__main__":
    main()
