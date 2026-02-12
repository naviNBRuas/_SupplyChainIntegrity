from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import click
from pydantic import ValidationError

from .crypto import generate_ed25519_keypair
from .signer import hash_artifact, load_envelope, load_pem, save_envelope, sign_artifact, verify_artifact


@click.group()
def cli() -> None:
    """Artifact signing and verification CLI."""


@cli.command()
@click.option("--private-out", type=click.Path(path_type=Path), required=True, help="Where to write the private key (PEM)")
@click.option("--public-out", type=click.Path(path_type=Path), required=True, help="Where to write the public key (PEM)")
def keygen(private_out: Path, public_out: Path) -> None:
    """Generate an ed25519 keypair."""
    priv, pub = generate_ed25519_keypair()
    private_out.write_text(priv)
    public_out.write_text(pub)
    click.echo(f"Wrote private key -> {private_out}")
    click.echo(f"Wrote public key  -> {public_out}")


@cli.command()
@click.argument("artifact", type=click.Path(path_type=Path, exists=True))
@click.option("--private-key", type=click.Path(path_type=Path, exists=True), required=True, help="PEM private key")
@click.option("--key-id", required=False, help="Identifier to embed in the signature")
@click.option("--out", type=click.Path(path_type=Path), required=True, help="Where to write the signature envelope (json)")
def sign(artifact: Path, private_key: Path, key_id: Optional[str], out: Path) -> None:
    """Sign an artifact and emit a signature envelope."""
    try:
        priv_pem = load_pem(private_key)
        envelope = sign_artifact(artifact, priv_pem, key_id=key_id)
        save_envelope(envelope, out)
        click.echo(f"Signed artifact SHA256={envelope.artifact_digest}")
        click.echo(f"Wrote envelope -> {out}")
    except ValueError as e:
        raise click.ClickException(f"Signing failed: {e}")
    except Exception as e:
        raise click.ClickException(f"Unexpected error during signing: {e}")


@cli.command()
@click.argument("artifact", type=click.Path(path_type=Path, exists=True))
@click.argument("envelope", type=click.Path(path_type=Path, exists=True))
@click.option("--public-key", type=click.Path(path_type=Path, exists=True), required=True, help="PEM public key")
def verify(artifact: Path, envelope: Path, public_key: Path) -> None:
    """Verify an artifact against a signature envelope."""
    try:
        env = load_envelope(envelope)
    except (json.JSONDecodeError, ValidationError) as e:
        raise click.ClickException(f"Invalid envelope format: {e}")

    expected_digest = env.artifact_digest
    actual_digest = hash_artifact(artifact)
    if expected_digest != actual_digest:
        raise click.ClickException("Artifact digest mismatch")
    
    try:
        pub_pem = load_pem(public_key)
        if not verify_artifact(env, pub_pem):
            raise click.ClickException("Signature verification failed")
    except ValueError as e:
        raise click.ClickException(f"Invalid public key: {e}")
    except Exception as e:
        raise click.ClickException(f"Verification error: {e}")
        
    click.echo("Verification succeeded")


def main() -> None:
    cli()


if __name__ == "__main__":  # pragma: no cover
    main()
