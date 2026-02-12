import pytest
from pathlib import Path
from cas_store.store import CAS

@pytest.fixture
def cas_root(tmp_path: Path) -> Path:
    return tmp_path / "cas_store"

@pytest.fixture
def cas(cas_root: Path) -> CAS:
    return CAS(cas_root)
