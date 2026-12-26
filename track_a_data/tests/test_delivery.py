"""Acceptance checks for the delivered workbook (A6)."""

import hashlib
import json
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import openpyxl
import pandas as pd
import pytest

from flourish.data import FEATURES, load_folds
from track_a_data.code import common, delivery


SHEETS = ["README", "raw_data", "modelling_data", "data_dictionary", "exclusions"]


@pytest.fixture
def small_sheets():
    return {
        "README": pd.DataFrame({"Item": ["Rows"], "Description": ["3"]}),
        "raw_data": pd.DataFrame({"child_id": [0, 1, 2], "FWC": [19.7021, 978.4998806, 54078.4], "K8Q32": [1, 99, 5]}),
        "modelling_data": pd.DataFrame({"child_id": [0, 1, 2], "K8Q32": [1.0, np.nan, 5.0]}),
    }


def test_read_back_accepts_an_equal_workbook(tmp_path, small_sheets):
    path = tmp_path / "small.xlsx"
    delivery.write_workbook(path, small_sheets)
    for name in ("raw_data", "modelling_data"):
        assert delivery.different_cells(path, name, small_sheets[name]) == 0


def test_read_back_finds_changed_and_emptied_cells(tmp_path, small_sheets):
    path = tmp_path / "small.xlsx"
    delivery.write_workbook(path, small_sheets)
    workbook = openpyxl.load_workbook(path)
    workbook["raw_data"]["C2"] = 2
    workbook["raw_data"]["B4"] = None
    workbook.save(path)
    assert delivery.different_cells(path, "raw_data", small_sheets["raw_data"]) == 2
    assert delivery.different_cells(path, "modelling_data", small_sheets["modelling_data"]) == 0


def test_read_back_refuses_a_missing_row(tmp_path, small_sheets):
    path = tmp_path / "small.xlsx"
    delivery.write_workbook(path, small_sheets | {"raw_data": small_sheets["raw_data"].iloc[:2]})
    with pytest.raises(ValueError, match="raw_data"):
        delivery.different_cells(path, "raw_data", small_sheets["raw_data"])


@pytest.fixture
def small_delivery(tmp_path, monkeypatch, small_sheets):
    """Let main() write a small workbook into a temporary folder. Return the list of written workbooks."""
    written, write = [], delivery.write_workbook
    monkeypatch.setattr(delivery, "ROOT", tmp_path)
    monkeypatch.setattr(delivery, "WORKBOOK", tmp_path / "Data.xlsx")
    monkeypatch.setattr(delivery, "CHECK", tmp_path / "check.json")
    monkeypatch.setattr(delivery, "raw_data", lambda: small_sheets["raw_data"])
    monkeypatch.setattr(delivery, "modelling_data", lambda: small_sheets["modelling_data"])
    monkeypatch.setattr(delivery, "ProcessPoolExecutor", ThreadPoolExecutor)  # processes would not see the small sheets
    monkeypatch.setattr(delivery, "write_workbook", lambda path, sheets: written.append(path) or write(path, sheets))
    return written


def test_a_workbook_that_differs_from_the_data_is_never_accepted(small_delivery, small_sheets, monkeypatch):
    write = delivery.write_workbook
    broken = small_sheets["raw_data"].astype(float)
    broken.iloc[1, 1] = np.nan
    monkeypatch.setattr(delivery, "write_workbook", lambda path, sheets: write(path, sheets | {"raw_data": broken}))
    for attempt in (1, 2):
        with pytest.raises(SystemExit, match="differs from the source data"):
            delivery.main()
        assert len(small_delivery) == attempt


def test_workbook_is_kept_until_the_folds_or_the_contract_change(small_delivery, tmp_path, monkeypatch):
    delivery.main()
    delivery.main()
    assert len(small_delivery) == 1
    (tmp_path / "folds_seed464.csv").write_text("child_id,fold\n0,1\n")
    monkeypatch.setattr(delivery, "CONTRACT", tmp_path)
    delivery.main()
    assert len(small_delivery) == 2
    monkeypatch.setattr(delivery, "CONTRACT_VERSION", "2")
    delivery.main()
    assert len(small_delivery) == 3
    delivery.main(fresh=True)
    assert len(small_delivery) == 4


def test_modelling_data_holds_the_model_input_before_filling():
    table = delivery.modelling_data()
    X, y, child_id = common.read_xy()
    assert table.columns.tolist() == ["child_id", "fold", "flourishing_all4", *FEATURES]
    assert table["child_id"].tolist() == child_id.tolist()
    assert table["fold"].tolist() == load_folds().tolist()
    assert table["flourishing_all4"].tolist() == y.tolist()
    pd.testing.assert_frame_equal(table[FEATURES], X)


def test_stored_check_covers_every_sheet():
    check = json.loads((common.RESULTS / "data_xlsx_check.json").read_text(encoding="utf-8"))
    assert list(check["sheets"]) == SHEETS
    assert check["sheets"]["raw_data"] == {"rows": 32_934, "columns": 155, "different_cells": 0}
    assert check["sheets"]["modelling_data"] == {"rows": 32_934, "columns": 134, "different_cells": 0}
    assert check["sheets"]["data_dictionary"]["rows"] == 155
    assert check["sheets"]["exclusions"]["rows"] == 29
    assert 10 < check["megabytes"] < 40


def test_workbook_on_disk_is_the_checked_one():
    path = common.RESULTS / "Data.xlsx"
    if not path.exists():
        pytest.skip("Data.xlsx is not in Git; run_all builds it")
    check = json.loads((common.RESULTS / "data_xlsx_check.json").read_text(encoding="utf-8"))
    assert hashlib.sha256(path.read_bytes()).hexdigest() == check["sha256"]
    workbook = openpyxl.load_workbook(path, read_only=True)
    assert workbook.sheetnames == SHEETS
    workbook.close()
