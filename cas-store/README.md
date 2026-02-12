# Content-Addressable Store (CAS)

Hash-addressed storage for artifacts, snapshots, and manifests to simplify integrity enforcement and deduplication.

## Scope
- Store/fetch by digest with optional metadata.
- Local filesystem and pluggable remote backends.
- CLI to push/pull and list objects.

## Integration
- Upstream for artifact-signing, reproducible-builds snapshots, tamper-detection manifests.
- Can publish digests to transparency-log or binary-transparency.

## Install
```bash
pip install -e .
```

## CLI usage
- Put artifact: `cas-store put /tmp/cas ./artifact.bin`
- Get artifact: `cas-store get /tmp/cas <digest> ./artifact-copy.bin`
- List digests: `cas-store ls /tmp/cas`
- Show metadata: `cas-store meta /tmp/cas <digest>`

## Library usage
```python
from cas_store import CAS

cas = CAS(Path("/tmp/cas"))
digest = cas.put_file(Path("artifact.bin"), metadata={"version": "1.0"})
data = cas.get_bytes(digest)
```

## Status
Functional local filesystem CAS; add remote backends (S3, GCS, Azure Blob) as needed.

## Standalone Installation

```bash
pip install git+https://github.com/navinBRuas/_SupplyChainIntegrity#subdirectory=cas-store
```

## Usage

```python
import cas_store
```

## Configuration

Configure storage roots, metadata handling, and backend selection via the CAS
constructor and CLI flags.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.
