from __future__ import annotations

import json
import logging
from pathlib import Path

import click

from sbom_generator.models import SBOM
from .scanner import load_advisories, scan_sbom
from .ingest import OSVClient

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

@click.group()
def main() -> None:
    """Vulnerability Feed Integration CLI."""
    pass

@main.command()
@click.option("--ecosystem", default="PyPI", help="Ecosystem to query (e.g., PyPI, npm).")
@click.option("--package", help="Specific package to query (optional).")
@click.option("--out", type=click.Path(path_type=Path), required=True, help="Output file for advisories.")
def ingest(ecosystem: str, package: str | None, out: Path) -> None:
    """Ingest advisories from a feed (OSV)."""
    client = OSVClient(ecosystem=ecosystem, package_name=package)
    logger.info(f"Fetching advisories for {ecosystem} (package={package})...")
    advisories = client.fetch()
    client.save(advisories, out)

@main.command()
@click.argument("sbom", type=click.Path(path_type=Path, exists=True))
@click.argument("advisories", type=click.Path(path_type=Path, exists=True))
@click.option("--out", type=click.Path(path_type=Path))
def scan(sbom: Path, advisories: Path, out: Path | None) -> None:
    """Scan an SBOM against an advisory file."""
    try:
        sbom_obj = SBOM.parse_raw(sbom.read_text())
    except Exception as e:
        logger.error(f"Failed to parse SBOM: {e}")
        raise click.Abort()

    adv = load_advisories(advisories)
    results = scan_sbom(sbom_obj, adv)
    
    payload = [r.dict() for r in results]
    text = json.dumps(payload, indent=2)
    
    if out:
        out.write_text(text)
        logger.info(f"Wrote results -> {out}")
    else:
        click.echo(text)

if __name__ == "__main__":  # pragma: no cover
    main()
