import sys
from unittest.mock import MagicMock

# Mock the transparency-log dependency since it's not available in this environment
module_name = "transparency_log"
if module_name not in sys.modules:
    mock_transparency_log = MagicMock()
    sys.modules[module_name] = mock_transparency_log
    sys.modules[f"{module_name}.log"] = MagicMock()
    sys.modules[f"{module_name}.models"] = MagicMock()

# Setup specific mocks that will be imported
from transparency_log.log import TransparencyLog
from transparency_log.models import InclusionProof

# We need to make sure these match what the code expects
# The code does:
# from transparency_log.log import TransparencyLog
# from transparency_log.models import InclusionProof
