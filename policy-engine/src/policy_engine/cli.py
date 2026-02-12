from __future__ import annotations

import logging
import json
from pathlib import Path
from typing import Any, Dict

import click

from .engine import EvaluationContext, evaluate
from .models import Policy

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

@click.command()
@click.option("--policy", type=click.Path(path_type=Path, exists=True), required=True, help="Policy file (json)")
@click.option("--ctx", type=click.Path(path_type=Path, exists=True), required=True, help="Context file (json)")
def main(policy: Path, ctx: Path) -> None:
    """Evaluate policy against context."""
    policy_obj = Policy.model_validate_json(policy.read_text())
    ctx_obj: Dict[str, Any] = json.loads(ctx.read_text())
    decision = evaluate(policy_obj, EvaluationContext(**ctx_obj))
    click.echo(json.dumps(decision.model_dump(), indent=2))
    if not decision.allow:
        raise click.ClickException("Policy denied")


if __name__ == "__main__":  # pragma: no cover
    main()
