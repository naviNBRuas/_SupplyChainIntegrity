import sys
from unittest.mock import MagicMock
import pytest
from pydantic import BaseModel

# Mock sbom_generator.models if not installed
try:
    import sbom_generator.models
except ImportError:
    mock_sbom_gen = MagicMock()
    
    # We need a real Pydantic model for SBOM so our code can use it
    class MockComponent(BaseModel):
        name: str
        version: str

    class MockSBOM(BaseModel):
        components: list[MockComponent]
        
        @classmethod
        def parse_raw(cls, json_str):
            return cls.parse_obj(json.loads(json_str))

    mock_sbom_gen.SBOM = MockSBOM
    mock_sbom_gen.Component = MockComponent
    
    sys.modules["sbom_generator"] = mock_sbom_gen
    sys.modules["sbom_generator.models"] = mock_sbom_gen

import json
