# _SupplyChainIntegrity

Foundational supply-chain security packages for attestation, signing, provenance, policy, and runtime integrity controls.

## Overview

`_SupplyChainIntegrity` provides modular components for building and operating secure software supply chains with independently consumable packages.

## Packages

- [`artifact-signing`](./artifact-signing/)
- [`audit-reporting`](./audit-reporting/)
- [`binary-transparency`](./binary-transparency/)
- [`build-attestation`](./build-attestation/)
- [`cas-store`](./cas-store/)
- [`cli-unifier`](./cli-unifier/)
- [`dependency-verifier`](./dependency-verifier/)
- [`examples-pipelines`](./examples-pipelines/)
- [`inventory-tracking`](./inventory-tracking/)
- [`key-management`](./key-management/)
- [`policy-engine`](./policy-engine/)
- [`provenance-aggregator`](./provenance-aggregator/)
- [`reproducible-builds`](./reproducible-builds/)
- [`risk-scoring`](./risk-scoring/)
- [`runtime-enforcement`](./runtime-enforcement/)
- [`sbom-generator`](./sbom-generator/)
- [`sdk-bindings`](./sdk-bindings/)
- [`secrets-config-hygiene`](./secrets-config-hygiene/)
- [`secure-build-runners`](./secure-build-runners/)
- [`supply-chain-analytics`](./supply-chain-analytics/)
- [`tamper-detection`](./tamper-detection/)
- [`transparency-log`](./transparency-log/)
- [`vuln-feed-integration`](./vuln-feed-integration/)

## Installation

### Option A: consume the whole repository

```bash
git submodule add https://github.com/navinBRuas/_SupplyChainIntegrity.git vendor/supplychain-integrity
```

### Option B: install a single package

```bash
pip install git+https://github.com/navinBRuas/_SupplyChainIntegrity#subdirectory=build-attestation
pip install git+https://github.com/navinBRuas/_SupplyChainIntegrity#subdirectory=artifact-signing
```

## Usage

1. Pick the package(s) needed for your supply-chain workflow.
2. Follow each package `README.md` for API/CLI usage and integration.
3. Pin versions/commits when consuming in production systems.

## Development

- Keep packages independently testable and composable.
- Run package-level tests/linting and update changelogs.
- Preserve compatibility expectations for downstream consumers.

## Governance & docs

- [GOVERNANCE.md](./GOVERNANCE.md)
- [SECURITY.md](./SECURITY.md)
- [SUPPORT.md](./SUPPORT.md)
- [CODE_OF_CONDUCT.md](./CODE_OF_CONDUCT.md)

## Version

`0.1.0`

## License

See [LICENSE](./LICENSE).
