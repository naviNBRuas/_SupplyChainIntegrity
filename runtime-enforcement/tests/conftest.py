import sys
import pytest
from unittest.mock import MagicMock

# Create mocks
mock_policy_engine = MagicMock()
mock_engine = MagicMock()
mock_models = MagicMock()

# Setup submodules
mock_policy_engine.engine = mock_engine
mock_policy_engine.models = mock_models

# Define Mock classes
class MockPolicy:
    @classmethod
    def parse_raw(cls, json_str):
        return cls()

class MockDecision:
    def __init__(self, allow=True, reasons=None):
        self.allow = allow
        self.reasons = reasons or []
    def dict(self):
        return {"allow": self.allow, "reasons": self.reasons}

# Attach to mocks
mock_models.Policy = MockPolicy
mock_models.Decision = MockDecision

# Configure evaluate default return
mock_engine.evaluate.return_value = MockDecision(True)

# Patch sys.modules
# We need to do this before any test imports the app code
sys.modules["policy_engine"] = mock_policy_engine
sys.modules["policy_engine.engine"] = mock_engine
sys.modules["policy_engine.models"] = mock_models

@pytest.fixture(scope="session", autouse=True)
def mock_policy_engine_fixture():
    # This just ensures the code above ran, which it does at module load time.
    # But we can also use this to reset mocks if needed.
    pass
