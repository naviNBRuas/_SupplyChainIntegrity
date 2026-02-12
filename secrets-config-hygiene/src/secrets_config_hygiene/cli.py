from __future__ import annotations

import json
import logging
import sys
from pathlib import Path
from typing import List

import click

from .scanner import Scanner, Finding

# Setup basic logging
logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("secrets_config_hygiene")


@click.command()
@click.argument("root", type=click.Path(path_type=Path, exists=True))
@click.option("--allowlist", type=click.Path(path_type=Path), help="File with paths/globs to ignore")
@click.option("--json", "output_json", is_flag=True, help="Output findings as JSON")
@click.option("--verbose", is_flag=True, help="Enable verbose logging")
def main(root: Path, allowlist: Path | None, output_json: bool, verbose: bool) -> None:
    """Recursively scan ROOT directory for secrets and config hygiene issues."""
    
    if verbose:
        logger.setLevel(logging.DEBUG)
        
    allow = []
    if allowlist and allowlist.exists():
        allow = [line.strip() for line in allowlist.read_text().splitlines() if line.strip() and not line.startswith("#")]
        
    scanner = Scanner(ignores=allow)
    logger.debug(f"Starting scan on {root} with ignores: {scanner.ignores}")
    
    findings = scanner.scan(root)
    
    if output_json:
        payload = [f.__dict__ for f in findings]
        click.echo(json.dumps(payload, indent=2))
    else:
        print_report(findings)
        
    if findings:
        sys.exit(1)


def print_report(findings: List[Finding]) -> None:
    if not findings:
        click.secho("No issues found.", fg="green")
        return

    click.secho(f"Found {len(findings)} issues:", fg="red", bold=True)
    
    # Group by file? Or just list
    for f in findings:
        loc = f"{f.path}:{f.line_number}" if f.line_number else f.path
        click.echo(f"  {click.style(loc, fg='cyan')}: [{click.style(f.kind, fg='yellow')}] {f.excerpt.strip()}")


if __name__ == "__main__":  # pragma: no cover
    main()