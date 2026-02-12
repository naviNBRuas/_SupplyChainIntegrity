from __future__ import annotations

import subprocess
import sys
from typing import List

import click
from cli_unifier.config import load_config

# Map of module names to their execution command prefix
MODULE_COMMANDS = {
    "build-attestation": [sys.executable, "-m", "build_attestation.cli"],
    "artifact-signing": [sys.executable, "-m", "artifact_signing.cli"],
    "dependency-verifier": [sys.executable, "-m", "dependency_verifier.cli"],
    "reproducible-builds": [sys.executable, "-m", "reproducible_builds.cli"],
    "tamper-detection": [sys.executable, "-m", "tamper_detection.cli"],
    "transparency-log": [sys.executable, "-m", "transparency_log.cli"],
    "binary-transparency": [sys.executable, "-m", "binary_transparency.cli"],
    "cas-store": [sys.executable, "-m", "cas_store.cli"],
    "policy-engine": [sys.executable, "-m", "policy_engine.cli"],
    "runtime-enforcement": [sys.executable, "-m", "runtime_enforcement.cli"],
    "sbom-generator": [sys.executable, "-m", "sbom_generator.cli"],
    "vuln-feed-integration": [sys.executable, "-m", "vuln_feed_integration.cli"],
    "secrets-config-hygiene": [sys.executable, "-m", "secrets_config_hygiene.cli"],
    "audit-reporting": [sys.executable, "-m", "audit_reporting.cli"],
}


class SCIUnifiedCLI(click.Group):
    """Unified CLI for Supply Chain Integrity modules."""

    def list_commands(self, ctx: click.Context) -> List[str]:
        return sorted(MODULE_COMMANDS.keys())

    def get_command(self, ctx: click.Context, cmd_name: str) -> click.Command | None:
        if cmd_name not in MODULE_COMMANDS:
            return None

        # Create a proxy command that forwards arguments to the subprocess
        @click.command(
            name=cmd_name,
            context_settings=dict(
                ignore_unknown_options=True,
                allow_extra_args=True,
                help_option_names=[],  # Disable auto-help to pass --help to submodule
            ),
            add_help_option=False, # We want --help to be passed to the subprocess
        )
        @click.pass_context
        def proxy_command(ctx: click.Context) -> None:
            """Delegates to the underlying module CLI."""
            # combine the command prefix with any arguments passed to this command
            cmd = MODULE_COMMANDS[cmd_name] + ctx.args
            
            # If the user explicitly asks for help on the subcommand (and we disabled click's help),
            # we need to make sure we don't swallow it if click handled it differently.
            # But since we set add_help_option=False and allow_extra_args=True, "--help" 
            # should just be in ctx.args.
            
            try:
                result = subprocess.run(cmd, text=True)
                sys.exit(result.returncode)
            except FileNotFoundError:
                click.echo(f"Error: Module executable not found for '{cmd_name}'.", err=True)
                click.echo(f"Expected command: {' '.join(cmd)}", err=True)
                sys.exit(1)
            except Exception as e:
                click.echo(f"Error executing module '{cmd_name}': {e}", err=True)
                sys.exit(1)

        return proxy_command


@click.command(cls=SCIUnifiedCLI)
@click.pass_context
def main(ctx: click.Context) -> None:
    """Supply Chain Integrity Unified CLI.
    
    Routes commands to specific installed modules.
    """
    # Load config and store in context
    ctx.ensure_object(dict)
    ctx.obj["config"] = load_config()


if __name__ == "__main__":
    main()