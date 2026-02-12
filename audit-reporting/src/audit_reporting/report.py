from __future__ import annotations

import html
from datetime import datetime, timezone
from typing import Dict, List, Any

from .protocols import EvidenceStore


def build_report_data(store: EvidenceStore) -> Dict[str, Any]:
    """
    Collects evidence from the store and structures it into a report dictionary.
    """
    entries: List[Dict[str, Any]] = []
    for artifact_id in store.list():
        try:
            bundle = store.get(artifact_id)
        except Exception:
            # Log error or handle missing bundle gracefully
            # For now, skip if error occurs during retrieval
            continue

        if not bundle:
            continue

        entries.append({
            "artifact_id": artifact_id,
            "digest": bundle.artifact_digest,
            "has_signature": bool(bundle.signature_envelope),
            "has_attestation": bool(bundle.attestation),
            "has_sbom": bool(bundle.sbom),
            "has_transparency": bool(bundle.transparency_proof),
            "vulnerabilities": bundle.vulnerabilities or [],
        })

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "artifacts": entries,
    }


def render_html(report_data: Dict[str, Any]) -> str:
    """
    Renders the report data into a basic HTML format.
    """
    artifacts_html = ""
    for art in report_data.get("artifacts", []):
        vulns = ", ".join(str(v) for v in art["vulnerabilities"]) if art["vulnerabilities"] else "None"
        artifacts_html += f"""
        <tr>
            <td>{html.escape(art["artifact_id"])}</td>
            <td><code>{html.escape(art["digest"][:12])}...</code></td>
            <td>{'✅' if art['has_signature'] else '❌'}</td>
            <td>{'✅' if art['has_attestation'] else '❌'}</td>
            <td>{'✅' if art['has_sbom'] else '❌'}</td>
            <td>{'✅' if art['has_transparency'] else '❌'}</td>
            <td>{html.escape(vulns)}</td>
        </tr>
        """

    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Audit Report</title>
        <style>
            body {{ font-family: sans-serif; margin: 2rem; }}
            table {{ border-collapse: collapse; width: 100%; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
            h1 {{ color: #333; }}
            .meta {{ color: #666; font-size: 0.9em; margin-bottom: 20px; }}
        </style>
    </head>
    <body>
        <h1>Supply Chain Audit Report</h1>
        <div class="meta">Generated at: {report_data.get('generated_at')}</div>
        <table>
            <thead>
                <tr>
                    <th>Artifact ID</th>
                    <th>Digest</th>
                    <th>Sig</th>
                    <th>Att</th>
                    <th>SBOM</th>
                    <th>Log</th>
                    <th>Vulnerabilities</th>
                </tr>
            </thead>
            <tbody>
                {artifacts_html}
            </tbody>
        </table>
    </body>
    </html>
    """
