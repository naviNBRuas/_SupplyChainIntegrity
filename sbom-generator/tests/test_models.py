from sbom_generator.models import SBOM, Component

def test_sbom_serialization():
    comp = Component(name="test", version="1.0", path="test", sha256="hash")
    sbom = SBOM(components=[comp])
    json_out = sbom.to_json()
    assert "test" in json_out
    assert "hash" in json_out
    
    sbom2 = SBOM.from_json(json_out)
    assert sbom2.components[0].name == "test"
