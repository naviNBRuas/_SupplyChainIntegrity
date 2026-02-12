from __future__ import annotations

import json
import logging
import sys
from pathlib import Path

import click

from .ledger import BinaryLedger, BinaryTransparencyError


@click.group()
@click.option("--verbose", is_flag=True, help="Enable debug logging.")
def cli(verbose: bool) -> None:
    """Binary transparency CLI."""
    log_level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        stream=sys.stderr
    )


@cli.command()
@click.argument("root", type=click.Path(path_type=Path))
@click.argument("digest", type=str)
@click.option("--meta", type=str, help="Optional metadata JSON")
def publish(root: Path, digest: str, meta: str | None) -> None:
    """Publish an artifact digest to the ledger.
    
    DIGEST should be in the format 'algo:hash' (e.g., sha256:deadbeef...).
    """
    try:
        ledger = BinaryLedger(root)
        metadata = json.loads(meta) if meta else None
        entry = ledger.publish(digest, metadata=metadata)
        click.echo(f"Published index={entry.index}")
        click.echo(f"Root: {ledger.root()}")
    except json.JSONDecodeError:
        raise click.BadParameter("Metadata must be valid JSON.")
    except (ValueError, BinaryTransparencyError) as e:
        raise click.ClickException(str(e))


@cli.command()
@click.argument("root", type=click.Path(path_type=Path))
@click.argument("index", type=int)
def proof(root: Path, index: int) -> None:
    """Get an inclusion proof for a specific index."""
    try:
        ledger = BinaryLedger(root)
        pr = ledger.proof(index)
        click.echo(pr.to_json())
    except BinaryTransparencyError as e:
        raise click.ClickException(str(e))


@cli.command()
@click.argument("root", type=click.Path(path_type=Path))
@click.argument("proof", type=str)
def verify(root: Path, proof: str) -> None:
    """Verify an inclusion proof against the local log state."""
    from transparency_log.models import InclusionProof

    try:
        ledger = BinaryLedger(root)
        pr = InclusionProof.from_json(proof)
        if not ledger.verify(pr):
            raise click.ClickException("Verification failed")
        click.echo("Verification succeeded")
    except Exception as e:
         # verify might return False or raise, catch generic errors too if malformed proof
        if isinstance(e, click.ClickException):
            raise
        raise click.ClickException(f"Verification process failed: {e}")


def main() -> None:
    cli()


if __name__ == "__main__":  # pragma: no cover
    main()
