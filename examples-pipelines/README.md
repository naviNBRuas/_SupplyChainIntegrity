# Pipeline Examples

Production-ready CI/CD templates demonstrating end-to-end Supply Chain Integrity flows.

## Overview

These pipelines demonstrate how to integrate the Supply Chain Integrity modules (`sbom-generator`, `artifact-signing`, `build-attestation`, etc.) into popular CI/CD systems.

The standard flow implemented is:
1.  **Build**: Compile/package the artifact.
2.  **SBOM**: Generate a Software Bill of Materials.
3.  **Sign**: Cryptographically sign the artifact using a private key (or keyless OIDC).
4.  **Attest**: Generate a SLSA provenance attestation.
5.  **Transparency**: Log the attestation to a transparency log (e.g., Rekor).
6.  **Verify**: Evaluate policy against the artifact and attestation.
7.  **Deploy**: Push the verified artifact.

## Prerequisites

- **Toolchain Modules**: The pipelines assume the following modules exist in the repository root (or are installed in the environment):
    - `sbom-generator/`
    - `artifact-signing/`
    - `build-attestation/`
    - `transparency-log/`
    - `cas-store/`
    - `policy-engine/`
- **Secrets**:
    - `SIGNING_KEY`: A private key (PEM format) or access to a KMS for signing operations.

## Platforms

### GitHub Actions (`github-actions.yml`)
- **Features**:
    - Secure permissions (least privilege).
    - Pinned actions for security.
    - Python environment caching.
    - Robust error handling and conditional steps.
- **Usage**: Copy to `.github/workflows/supply-chain.yml`.

### GitLab CI (`gitlab-ci.yml`)
- **Features**:
    - Efficient dependency caching (`.pip-cache`).
    - Artifact passing between stages.
    - Conditional execution using `rules`.
    - Simulated environment checks.
- **Usage**: Copy content to `.gitlab-ci.yml`.

### Tekton (`tekton-pipeline.yaml`)
- **Features**:
    - Workspace definitions for sharing data between tasks.
    - Parameterized inputs (repo URL, revision).
    - logical task ordering with `runAfter`.
- **Usage**: Apply to your Kubernetes cluster. Requires `Task` definitions for `build-task`, `sbom-task`, etc., to be present.

## Status
Production-ready templates. Ready for integration and customization.

## Standalone Installation

```bash
git clone https://github.com/navinBRuas/_SupplyChainIntegrity.git
```

Use `examples-pipelines/` directly in your CI/CD repository.

## Usage

Copy the pipeline template for your platform and adapt the module paths and
secrets to your environment.

## Configuration

Configure module paths, signing keys, and policy bundles via CI variables and
pipeline parameters.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.
