from __future__ import annotations

import sys
from pathlib import Path
from typing import List

import click

from .snapshot import create_snapshot, diff_snapshots, load_snapshot, save_snapshot, SnapshotError


@click.group()
@click.version_option()
def cli() -> None:
    """Reproducible build snapshot tooling."""


@cli.command()
@click.argument("root", type=click.Path(path_type=Path, exists=True, file_okay=False))
@click.option("--out", type=click.Path(path_type=Path), required=True, help="Where to write the snapshot json")
@click.option("--ignore", multiple=True, help="Patterns/names to ignore (e.g. .git, dist)")
def snapshot(root: Path, out: Path, ignore: List[str]) -> None:
    """Create a deterministic snapshot of a build output directory."""
    try:
        snap = create_snapshot(root, ignores=ignore if ignore else None)
        save_snapshot(snap, out)
        click.echo(f"Snapshot created for {root} with {len(snap.files)} files -> {out}")
    except SnapshotError as e:
        click.echo(f"Error creating snapshot: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Unexpected error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("snapshot_a", type=click.Path(path_type=Path, exists=True, dir_okay=False))
@click.argument("snapshot_b", type=click.Path(path_type=Path, exists=True, dir_okay=False))
def compare(snapshot_a: Path, snapshot_b: Path) -> None:
    """Compare two snapshots for reproducibility differences."""
    try:
        a = load_snapshot(snapshot_a)
        b = load_snapshot(snapshot_b)
        diff = diff_snapshots(a, b)

        def _print(label: str, items: set[str]) -> None:
            if not items:
                click.echo(f"{label}: none")
            else:
                click.echo(f"{label} ({len(items)}):")
                for item in sorted(items):
                    click.echo(f"  - {item}")

        _print("Added", diff.added)
        _print("Removed", diff.removed)
        _print("Changed", diff.changed)

        if not diff.has_changes():
            click.echo("Snapshots match (reproducible)")
        else:
            click.echo("Differences detected")
            sys.exit(1) # Non-zero exit code on difference
            
    except SnapshotError as e:
        click.echo(f"Error comparing snapshots: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Unexpected error: {e}", err=True)
        sys.exit(1)


def main() -> None:
    cli()


if __name__ == "__main__":  # pragma: no cover
    main()
