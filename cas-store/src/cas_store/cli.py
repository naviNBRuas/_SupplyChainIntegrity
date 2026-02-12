from __future__ import annotations

import json
from pathlib import Path

import click

from .store import CAS
from .exceptions import CASStoreError, DigestNotFoundError


@click.group()
def cli() -> None:
    """Content-addressable store CLI."""


@cli.command()
@click.argument("root", type=click.Path(path_type=Path))
@click.argument("file", type=click.Path(path_type=Path, exists=True))
@click.option("--metadata", type=str, help="Optional JSON metadata string")
def put(root: Path, file: Path, metadata: str | None) -> None:
    try:
        cas = CAS(root)
        meta_obj = None
        if metadata:
            try:
                meta_obj = json.loads(metadata)
            except json.JSONDecodeError as exc:
                raise click.ClickException(f"Invalid metadata JSON: {exc}")
        
        digest = cas.put_file(file, metadata=meta_obj)
        click.echo(digest)
    except CASStoreError as e:
        raise click.ClickException(str(e))


@cli.command()
@click.argument("root", type=click.Path(path_type=Path))
@click.argument("digest", type=str)
@click.argument("out", type=click.Path(path_type=Path))
def get(root: Path, digest: str, out: Path) -> None:
    try:
        cas = CAS(root)
        cas.get_file(digest, out)
        click.echo(f"Wrote {out}")
    except DigestNotFoundError:
        raise click.ClickException(f"Digest not found: {digest}")
    except CASStoreError as e:
        raise click.ClickException(str(e))


@cli.command("ls")
@click.argument("root", type=click.Path(path_type=Path))
def ls(root: Path) -> None:
    try:
        cas = CAS(root)
        for d in cas.list():
            click.echo(d)
    except CASStoreError as e:
        raise click.ClickException(str(e))


@cli.command()
@click.argument("root", type=click.Path(path_type=Path))
@click.argument("digest", type=str)
def meta(root: Path, digest: str) -> None:
    try:
        cas = CAS(root)
        md = cas.metadata(digest)
        if md is None:
            raise click.ClickException(f"No metadata found for {digest}")

        click.echo(json.dumps(md, indent=2))
    except CASStoreError as e:
        raise click.ClickException(str(e))


def main() -> None:
    cli()


if __name__ == "__main__":  # pragma: no cover
    main()