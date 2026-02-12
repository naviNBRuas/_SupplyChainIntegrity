from __future__ import annotations

import base64
from pathlib import Path

import click

from .providers import FileKeyProvider
from .exceptions import KeyManagementError


@click.group()
def cli() -> None:
    """Key management CLI."""


@cli.command()
@click.argument("dir", type=click.Path(path_type=Path))
@click.option("--key-id", type=str, help="Optional key id")
def keygen(dir: Path, key_id: str | None) -> None:
    try:
        provider = FileKeyProvider(dir)
        handle = provider.create_key(key_id=key_id)
        click.echo(f"Created key {handle.key_id}")
        click.echo(f"Public: {dir}/{handle.key_id}.pub")
        click.echo(f"Private: {dir}/{handle.key_id}.key")
    except KeyManagementError as e:
        raise click.ClickException(f"Error: {e}")


@cli.command()
@click.argument("dir", type=click.Path(path_type=Path))
@click.argument("key-id", type=str)
@click.argument("payload", type=str)
def sign(dir: Path, key_id: str, payload: str) -> None:
    try:
        provider = FileKeyProvider(dir)
        sig = provider.sign(key_id, payload.encode())
        click.echo(base64.b64encode(sig).decode())
    except KeyManagementError as e:
        raise click.ClickException(f"Error: {e}")


@cli.command()
@click.argument("dir", type=click.Path(path_type=Path))
@click.argument("key-id", type=str)
def public(dir: Path, key_id: str) -> None:
    try:
        provider = FileKeyProvider(dir)
        click.echo(provider.get_public_key(key_id))
    except KeyManagementError as e:
        raise click.ClickException(f"Error: {e}")


def main() -> None:
    cli()


if __name__ == "__main__":  # pragma: no cover
    main()
