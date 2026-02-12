from __future__ import annotations

from pathlib import Path
from typing import Optional

import click

from .attestor import (
    create_attestation,
    load_attestation,
    load_pem,
    save_attestation,
    save_keypair,
)
from .crypto import generate_ed25519_keypair
from .models import AttestationMetadata


@click.group()
def cli() -> None:
    """Build attestation tooling (keygen, attest, verify)."""


@cli.command()
@click.option("--private-out", type=click.Path(path_type=Path), required=True, help="Where to write the private key (PEM)")
@click.option("--public-out", type=click.Path(path_type=Path), required=True, help="Where to write the public key (PEM)")
def keygen(private_out: Path, public_out: Path) -> None:
    """Generate an ed25519 keypair for signing build attestations."""
    priv, pub = generate_ed25519_keypair()
    save_keypair(priv, pub, private_out, public_out)
    click.echo(f"Wrote private key -> {private_out}")
    click.echo(f"Wrote public key  -> {public_out}")


@cli.command()
@click.argument("artifact", type=click.Path(path_type=Path, exists=True))
@click.option("--builder-id", required=True, help="Identifier of the builder (e.g., CI job)")
@click.option("--build-type", required=True, help="Type of build, e.g., container-image")
@click.option("--build-id", required=False, help="Unique build invocation id")
@click.option("--material", multiple=True, help="Material/input used in the build")
@click.option("--env", multiple=True, help="Environment key=value entries", metavar="KEY=VALUE")
@click.option("--private-key", type=click.Path(path_type=Path, exists=True), required=True, help="PEM private key")
@click.option("--key-id", required=False, help="Identifier to embed for the signing key")
@click.option("--out", type=click.Path(path_type=Path), required=True, help="Output attestation path (json)")
def attest(
    artifact: Path,
    builder_id: str,
    build_type: str,
    build_id: Optional[str],
    material: tuple[str, ...],
    env: tuple[str, ...],
    private_key: Path,
    key_id: Optional[str],
    out: Path,
) -> None:
    """Create and sign an attestation for an artifact."""
    env_map = {}
    for entry in env:
        if "=" not in entry:
            raise click.ClickException(f"Invalid env entry (expected KEY=VALUE): {entry}")
        k, v = entry.split("=", 1)
        env_map[k] = v

    metadata = AttestationMetadata(
        builder_id=builder_id,
        build_type=build_type,
        build_id=build_id,
        materials=list(material),
        environment=env_map,
    )
    priv_pem = load_pem(private_key)
    attestation = create_attestation(artifact, metadata, priv_pem, key_id=key_id)
    save_attestation(attestation, out)
    click.echo(f"Attested artifact SHA256={attestation.subject_digest}")
    click.echo(f"Wrote attestation -> {out}")


@cli.command()
@click.argument("attestation", type=click.Path(path_type=Path, exists=True))
@click.option("--public-key", type=click.Path(path_type=Path, exists=True), required=True, help="PEM public key")
def verify(attestation: Path, public_key: Path) -> None:
    """Verify an attestation signature."""
    att = load_attestation(attestation)
    pub_pem = load_pem(public_key)

    if not att.signature:
        raise click.ClickException("No signature present in attestation")

    from .attestor import verify_attestation as _verify

    if not _verify(att, pub_pem):
        raise click.ClickException("Verification failed")

    click.echo("Verification succeeded")


def main() -> None:
    cli()


if __name__ == "__main__":  # pragma: no cover
    main()
