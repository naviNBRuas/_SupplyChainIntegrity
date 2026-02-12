from sbom_generator.normalize import normalize

def test_normalize_cyclonedx():
    raw = """
    {
      "bomFormat": "CycloneDX",
      "metadata": { "component": { "name": "source-app" } },
      "components": [
        {
          "name": "lib-a",
          "version": "1.2.3",
          "hashes": [
            { "alg": "SHA-256", "content": "deadbeef" }
          ]
        }
      ]
    }
    """
    sbom = normalize(raw)
    assert sbom.format == "cyclonedx"
    assert sbom.source == "source-app"
    assert len(sbom.components) == 1
    assert sbom.components[0].name == "lib-a"
    assert sbom.components[0].sha256 == "deadbeef"

def test_normalize_spdx():
    raw = """
    {
      "spdxVersion": "SPDX-2.2",
      "name": "source-spdx",
      "packages": [
        {
          "name": "lib-b",
          "versionInfo": "2.0.0",
          "checksums": [
            { "algorithm": "SHA256", "checksumValue": "cafebabe" }
          ]
        }
      ]
    }
    """
    sbom = normalize(raw)
    assert sbom.format == "spdx"
    assert sbom.source == "source-spdx"
    assert len(sbom.components) == 1
    assert sbom.components[0].name == "lib-b"
    assert sbom.components[0].sha256 == "cafebabe"
