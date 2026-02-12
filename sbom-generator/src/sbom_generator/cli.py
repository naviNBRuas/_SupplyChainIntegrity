from __future__ import annotations

import logging
import sys
from pathlib import Path

import click

from .generate import generate_directory_sbom
from .normalize import normalize

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


@click.group()
def cli() -> None:
    """SBOM generation/normalization CLI."""


@cli.command()
@click.argument("root", type=click.Path(path_type=Path, exists=True))
@click.option("--out", type=click.Path(path_type=Path), required=True)
@click.option("--source", type=str, help="Source identifier")
@click.option("--ignore", multiple=True, help="Glob patterns to ignore (e.g. '*.log')")
def generate(root: Path, out: Path, source: str | None, ignore: tuple[str, ...]) -> None:
    try:
        sbom = generate_directory_sbom(root, source=source, ignores=ignore)
        out.write_text(sbom.to_json())
        click.echo(f"Wrote SBOM -> {out}")
    except Exception as e:
        logger.error(f"Generation failed: {e}")
        sys.exit(1)


@cli.command()
@click.argument("input", type=click.Path(path_type=Path, exists=True))
@click.option("--out", type=click.Path(path_type=Path), required=True)
def normalize_cmd(input: Path, out: Path) -> None:
    try:
        content = input.read_text()
        sbom = normalize(content)
        out.write_text(sbom.to_json())
        click.echo(f"Normalized SBOM -> {out}")
    except Exception as e:
        logger.error(f"Normalization failed: {e}")
        sys.exit(1)


def main() -> None:
    cli()


if __name__ == "__main__":  # pragma: no cover
    main()
