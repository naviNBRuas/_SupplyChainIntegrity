from __future__ import annotations

import json
import logging
import sys
from pathlib import Path
from typing import Optional

import click

from .report import build_report_data, render_html

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("audit_reporting")


@click.command()
@click.argument("store_path", type=click.Path(path_type=Path, exists=True), metavar="STORE")
@click.option("--out", type=click.Path(path_type=Path), help="Output file path.")
@click.option(
    "--format", "output_format",
    type=click.Choice(["json", "html"], case_sensitive=False),
    default="json",
    help="Output format (default: json).",
)
def main(store_path: Path, out: Optional[Path], output_format: str) -> None:
    """
    Generate audit reports from a provenance evidence store.
    
    STORE: Path to the evidence store directory.
    """
    try:
        # Import here to avoid import error if dependency is missing during help generation
        # or if running in an environment where it's mocked elsewhere
        from provenance_aggregator.store import EvidenceStore
    except ImportError:
        logger.error("Dependency 'provenance-aggregator' not found. Please install it.")
        sys.exit(1)

    logger.info(f"Loading evidence from {store_path}")
    try:
        es = EvidenceStore(store_path)
        report_data = build_report_data(es)
    except Exception as e:
        logger.error(f"Failed to build report: {e}")
        sys.exit(1)

    output_content = ""
    if output_format == "json":
        output_content = json.dumps(report_data, indent=2)
    elif output_format == "html":
        output_content = render_html(report_data)

    if out:
        try:
            out.write_text(output_content)
            logger.info(f"Report written to {out}")
        except OSError as e:
            logger.error(f"Failed to write output file: {e}")
            sys.exit(1)
    else:
        click.echo(output_content)


if __name__ == "__main__":  # pragma: no cover
    main()
