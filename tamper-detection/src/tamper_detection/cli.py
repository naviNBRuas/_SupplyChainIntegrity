from __future__ import annotations

from pathlib import Path
from typing import Tuple

import click

from .manifest import create_manifest, diff_manifest, load_manifest, save_manifest


@click.group()
def cli() -> None:
    """Tamper detection CLI."""


@cli.command()
@click.argument("root", type=click.Path(path_type=Path, exists=True))
@click.option("--out", type=click.Path(path_type=Path), required=True, help="Where to write the integrity manifest (json)")
@click.option("--ignore", multiple=True, help="Glob patterns to ignore (can be used multiple times)")
def record(root: Path, out: Path, ignore: Tuple[str, ...]) -> None:
    """
    Record a manifest of current files and hashes.

    ROOT is the directory to scan.
    """
    try:
        manifest = create_manifest(root, ignore_patterns=ignore)
        save_manifest(manifest, out)
        click.echo(f"Recorded manifest for {root} with {len(manifest.files)} files -> {out}")
    except Exception as e:
        raise click.ClickException(f"Failed to record manifest: {e}")


@cli.command()
@click.argument("root", type=click.Path(path_type=Path, exists=True))
@click.argument("manifest", type=click.Path(path_type=Path, exists=True))
@click.option("--ignore", multiple=True, help="Glob patterns to ignore (can be used multiple times)")
def check(root: Path, manifest: Path, ignore: Tuple[str, ...]) -> None:
    """
    Check current state against a recorded manifest.

    ROOT is the directory to check.
    MANIFEST is the path to the previously recorded manifest file.
    """
    try:
        man = load_manifest(manifest)
        diff = diff_manifest(man, root, ignore_patterns=ignore)
    except Exception as e:
        raise click.ClickException(f"Failed to check manifest: {e}")

    def _print(label: str, items: set[str]) -> None:
        if not items:
            click.echo(f"{label}: none")
        else:
            click.echo(f"{label} ({len(items)}):")
            for item in sorted(items):
                click.echo(f"  - {item}")

    _print("Added", diff["added"])
    _print("Removed", diff["removed"])
    _print("Changed", diff["changed"])
    _print("Unreadable", diff.get("unreadable", set()))

    if any(diff.values()):
        raise click.ClickException("Tampering detected")
    click.echo("No tampering detected")


def main() -> None:
    cli()


if __name__ == "__main__":  # pragma: no cover
    main()
