from __future__ import annotations

import logging
import sys
from pathlib import Path

import click

from .models import EvidenceBundle
from .store import EvidenceStore

@click.group()
@click.option("--verbose", "-v", is_flag=True, help="Enable verbose logging")
def cli(verbose: bool) -> None:
    """Provenance aggregator CLI."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(level=level, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", stream=sys.stderr)


@cli.command()
@click.argument("root", type=click.Path(path_type=Path))
@click.argument("artifact_id", type=str)
@click.option("--bundle", type=click.Path(path_type=Path, exists=True), required=True, help="Evidence bundle JSON file")
def put(root: Path, artifact_id: str, bundle: Path) -> None:
    """Store an evidence bundle."""
    try:
        store = EvidenceStore(root)
        try:
            b = EvidenceBundle.from_json(bundle.read_text())
        except Exception as e:
             raise click.ClickException(f"Invalid bundle JSON: {e}")
        
        if b.artifact_id != artifact_id:
            raise click.ClickException(f"artifact_id mismatch: bundle has '{b.artifact_id}', expected '{artifact_id}'")
        store.put(b)
        click.echo(f"Stored evidence for {artifact_id}")
    except Exception as e:
        # Wrap unexpected errors if not already ClickException
        if isinstance(e, click.ClickException):
            raise
        logging.exception("Unexpected error in put")
        raise click.ClickException(str(e))


@cli.command()
@click.argument("root", type=click.Path(path_type=Path))
@click.argument("artifact_id", type=str)
def get(root: Path, artifact_id: str) -> None:
    """Retrieve an evidence bundle."""
    store = EvidenceStore(root)
    b = store.get(artifact_id)
    if not b:
        raise click.ClickException(f"Evidence for '{artifact_id}' not found")
    click.echo(b.to_json())


@cli.command("ls")
@click.argument("root", type=click.Path(path_type=Path))
def ls(root: Path) -> None:
    """List all stored artifacts."""
    store = EvidenceStore(root)
    for item in store.list():
        click.echo(item)

@cli.command()
@click.argument("root", type=click.Path(path_type=Path))
@click.argument("artifact_id", type=str)
def delete(root: Path, artifact_id: str) -> None:
    """Delete an evidence bundle."""
    store = EvidenceStore(root)
    store.delete(artifact_id)
    click.echo(f"Deleted {artifact_id}")

@cli.command()
@click.argument("root", type=click.Path(path_type=Path))
@click.option("--output", "-o", type=click.Path(path_type=Path), help="Output file (default: stdout)")
def export(root: Path, output: Path | None) -> None:
    """Export all evidence bundles as JSON Lines."""
    store = EvidenceStore(root)
    items = store.list()
    
    out_stream = output.open("w") if output else sys.stdout
    
    try:
        for aid in items:
            b = store.get(aid)
            if b:
                out_stream.write(b.to_json() + "\n")
    finally:
        if output:
            out_stream.close()

def main() -> None:
    cli()


if __name__ == "__main__":  # pragma: no cover
    main()