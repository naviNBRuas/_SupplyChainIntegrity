# Key Management & Rotation

KMS/HSM-friendly key lifecycle utilities for signing/verification across modules.

## Scope
- Adapters for cloud KMS/HSM and file-based keys.
- Key rotation workflows and trust bundle publication.
- CLI for key discovery, rotation, and trust root export.

## Integration
- Upstream for artifact-signing, build-attestation, binary-transparency, and runtime-enforcement.
- Publishes trust bundles for policy-engine and verifiers.

## Install
```bash
pip install -e .
```

## CLI usage
- Generate key: `key-mgr keygen /keys --key-id main-2024`
- Sign payload: `key-mgr sign /keys main-2024 "hello"`
- Get public key: `key-mgr public /keys main-2024`

## Library usage
```python
from key_management import FileKeyProvider

provider = FileKeyProvider(Path("/keys"))
handle = provider.create_key(key_id="main-2024")
signature = provider.sign(handle.key_id, b"payload")
```

## Status
File-based provider implemented; add KMS/HSM backends and rotation playbooks next.

## Standalone Installation

```bash
pip install git+https://github.com/navinBRuas/_SupplyChainIntegrity#subdirectory=key-management
```

## Usage

```python
import key_management
```

## Configuration

Configure key storage roots, rotation schedules, and trust bundle outputs via
CLI flags or provider configuration.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.
