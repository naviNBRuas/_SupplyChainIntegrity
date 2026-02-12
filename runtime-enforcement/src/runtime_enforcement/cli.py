from __future__ import annotations

import json
import logging
import sys
from pathlib import Path

import click

from policy_engine.models import Policy
from .admission import evaluate_admission, enforce, EnforcementMode

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)


@click.command()
@click.option(
    "--policy", 
    type=click.Path(path_type=Path, exists=True, dir_okay=False, readable=True), 
    required=True,
    help="Path to the policy JSON file."
)
@click.option(
    "--evidence", 
    type=click.Path(path_type=Path, exists=True, dir_okay=False, readable=True), 
    required=True,
    help="Path to the evidence JSON file."
)
@click.option(
    "--mode",
    type=click.Choice([m.value for m in EnforcementMode], case_sensitive=False),
    default=EnforcementMode.BLOCK.value,
    help="Enforcement mode: block (default), warn, log."
)
def main(policy: Path, evidence: Path, mode: str) -> None:
    """Runtime enforcement CLI."""
    try:
        policy_content = policy.read_text(encoding="utf-8")
        pol = Policy.parse_raw(policy_content)
    except Exception as e:
        raise click.ClickException(f"Failed to read or parse policy file: {e}")

    try:
        evidence_content = evidence.read_text(encoding="utf-8")
        ev = json.loads(evidence_content)
    except Exception as e:
        raise click.ClickException(f"Failed to read or parse evidence file: {e}")

    try:
        decision = evaluate_admission(pol, ev)
        
        # Output the raw decision to stdout for piping tools
        click.echo(json.dumps(decision.dict(), indent=2))
        
        # Apply enforcement logic
        enforcement_mode = EnforcementMode(mode)
        try:
            enforce(decision, enforcement_mode)
        except RuntimeError as e:
            # We explicitly exit with error code 1 for blocking denials
            sys.exit(1)
            
    except Exception as e:
        # Unexpected errors during evaluation
        # If it was a RuntimeError from enforce, we already caught it (or sys.exit(1))
        # This catches other issues.
        logger.error(f"Error during evaluation: {e}")
        sys.exit(2)


if __name__ == "__main__":  # pragma: no cover
    main()