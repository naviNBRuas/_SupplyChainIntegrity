# SDK Bindings

Language-specific helpers for consumers beyond Python.

## Scope
- Minimal bindings/clients for Go and JavaScript to interact with signatures, attestations, and transparency services.
- Shared schema definitions and generated clients when APIs are published.

## Integration
- Targets downstream services needing lightweight verification without adopting Python stacks.

## Roadmap (initial)
- Define API surface and schemas.
- Generate or handcraft Go/JS clients for core verification flows.

## Status
Initial implementation complete (Go & JS).

## Usage Notes
Both the Go and JavaScript clients expect the input JSON for Attestations and Signatures to follow this simple Envelope format:

```json
{
  "payload": "<base64_encoded_data>",
  "signature": "<base64_encoded_signature>"
}
```

The `payload` and `signature` fields must be Base64 encoded strings.
Public keys must be provided as PEM-encoded Ed25519 keys.

## Standalone Installation

```bash
git clone https://github.com/navinBRuas/_SupplyChainIntegrity.git
```

Use `sdk-bindings/` and its language-specific subfolders directly.

## Usage

Follow the Go/JS client README or examples for verification workflows.

## Configuration

Configure endpoints and key paths in client constructors or environment
variables as documented in the language-specific bindings.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.
