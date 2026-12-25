"""The strict CSV is not in Git, so every test here is skipped when it is absent."""

import io
import zipfile

import pytest

from build_strict_feature_manifest import DATA


def pytest_collection_modifyitems(items):
    if not DATA.exists():
        skip = pytest.mark.skip(reason=f"{DATA.name} is not available locally")
        for item in items:
            if "track_a_data" in item.path.parts:
                item.add_marker(skip)


@pytest.fixture(scope="session")
def office_parts():
    """Return a function that lists the parts of an Office file, also those of a workbook inside it.

    Whole files are not compared, because another compression library gives other bytes.
    """
    def parts(source) -> dict:
        with zipfile.ZipFile(source) as package:
            return {name: parts(io.BytesIO(package.read(name))) if name.endswith(".xlsx") else package.read(name)
                    for name in package.namelist()}
    return parts
