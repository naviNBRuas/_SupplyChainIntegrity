from __future__ import annotations

import json
from pathlib import Path

import click

from .log import TransparencyLog
from .models import InclusionProof


@click.group()
def cli() -> None:
    """Transparency log CLI."""


@cli.command()
@click.argument("root", type=click.Path(path_type=Path))
@click.argument("payload", type=str)
def append(root: Path, payload: str) -> None:
    """Append a JSON payload to the log."""
    log = TransparencyLog(root)
    try:
        obj = json.loads(payload)
    except Exception as exc:  # noqa: BLE001
        raise click.ClickException(f"Invalid JSON payload: {exc}")
    entry = log.append(obj)
    click.echo(f"Appended entry index={entry.index} leaf={entry.leaf_hash}")
    root_hash = log.root()
    if root_hash:
        click.echo(f"Root: {root_hash}")


@cli.command()
@click.argument("root", type=click.Path(path_type=Path))
@click.argument("index", type=int)
def proof(root: Path, index: int) -> None:
    """Get inclusion proof for an entry."""
    log = TransparencyLog(root)
    try:
        proof_obj = log.get_proof(index)
    except IndexError:
        raise click.ClickException("Index out of range")
    click.echo(proof_obj.to_json())


@cli.command()
@click.argument("root", type=click.Path(path_type=Path))
@click.argument("proof", type=str)
def verify(root: Path, proof: str) -> None:
    """Verify an inclusion proof (supply as JSON string)."""
    log = TransparencyLog(root)
    try:
        proof_obj = InclusionProof.from_json(proof)
    except Exception as exc:  # noqa: BLE001
        raise click.ClickException(f"Invalid proof JSON: {exc}")
    if not log.verify(proof_obj):
        raise click.ClickException("Verification failed")
    click.echo("Verification succeeded")


@cli.command()
@click.argument("root", type=click.Path(path_type=Path))
def show(root: Path) -> None:
    """Show log size and root."""
    log = TransparencyLog(root)
    entries = log.entries()
    click.echo(f"Entries: {len(entries)}")
    root_hash = log.root()
    click.echo(f"Root: {root_hash}")


def main() -> None:
    cli()


if __name__ == "__main__":  # pragma: no cover
    main()
