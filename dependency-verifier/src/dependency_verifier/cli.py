from __future__ import annotations

import json
from pathlib import Path

import click
from pydantic import ValidationError

from .models import SBOM
from .verifier import summarize, verify_sbom


@click.group()
def cli() -> None:
    """Dependency verification CLI."""


@cli.command()
@click.argument("sbom", type=click.Path(path_type=Path, exists=True))
@click.option("--base-dir", type=click.Path(path_type=Path), default=Path("."), help="Base directory for resolving relative paths")
@click.option("--json", "json_output", is_flag=True, help="Output results as JSON")
def verify(sbom: Path, base_dir: Path, json_output: bool) -> None:
    """Verify dependency digests (and optional signatures) from an SBOM."""
    try:
        model = SBOM.model_validate_json(sbom.read_text())
    except ValidationError as e:
        if json_output:
             click.echo(json.dumps({"error": f"Invalid SBOM format: {e}"}))
             raise click.exceptions.Exit(1)
        raise click.ClickException(f"Invalid SBOM format: {e}")

    results = verify_sbom(model, base_dir)
    total, failures = summarize(results)

    if json_output:
        output = {
            "summary": {"total": total, "failures": failures},
            "results": [
                {
                    "name": r.entry.name,
                    "version": r.entry.version,
                    "path": r.entry.path,
                    "status": "ok" if r.ok else "fail",
                    "reason": r.reason
                }
                for r in results
            ]
        }
        click.echo(json.dumps(output, indent=2))
        if failures:
            raise click.exceptions.Exit(1)
    else:
        for res in results:
            status = "OK" if res.ok else "FAIL"
            click.echo(f"[{status}] {res.entry.name}@{res.entry.version} ({res.entry.path}) {res.reason or ''}")

        if failures:
            raise click.ClickException(f"{failures}/{total} dependencies failed verification")
        click.echo(f"All {total} dependencies verified")


def main() -> None:
    cli()


if __name__ == "__main__":  # pragma: no cover
    main()
