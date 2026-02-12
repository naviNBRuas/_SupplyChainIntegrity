import os
import logging
from contextlib import asynccontextmanager
from typing import Any, Dict

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from policy_engine.models import Policy
from .admission import evaluate_admission, enforce, EnforcementMode

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("runtime-enforcement-webhook")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load policy on startup
    policy_path = os.getenv("POLICY_PATH", "policy.json")
    try:
        if os.path.exists(policy_path):
            with open(policy_path, "r") as f:
                policy_content = f.read()
                app.state.policy = Policy.parse_raw(policy_content)
            logger.info(f"Loaded policy from {policy_path}")
        else:
            logger.warning(f"Policy file {policy_path} not found. Starting without policy (requests will fail).")
            app.state.policy = None
    except Exception as e:
        logger.error(f"Failed to load policy from {policy_path}: {e}")
        # In production, we might want to crash, but let's allow startup for health checks
        app.state.policy = None
    
    yield
    
    # Cleanup on shutdown (if any)
    pass

app = FastAPI(title="Runtime Enforcement Webhook", lifespan=lifespan)

class AdmissionRequest(BaseModel):
    evidence: Dict[str, Any]

@app.get("/health")
async def health():
    policy_loaded = getattr(app.state, "policy", None) is not None
    return {"status": "ok", "policy_loaded": policy_loaded}

@app.post("/validate")
async def validate(request: AdmissionRequest):
    policy: Policy | None = getattr(app.state, "policy", None)
    if not policy:
        raise HTTPException(status_code=503, detail="Policy not loaded")
    
    # Check enforcement mode from env, default to BLOCK
    mode_str = os.getenv("ENFORCEMENT_MODE", "block")
    try:
        mode = EnforcementMode(mode_str.lower())
    except ValueError:
        logger.warning(f"Invalid ENFORCEMENT_MODE '{mode_str}', defaulting to BLOCK")
        mode = EnforcementMode.BLOCK

    decision = evaluate_admission(policy, request.evidence)
    
    try:
        allowed = enforce(decision, mode=mode)
    except RuntimeError as e:
        # Blocked
        raise HTTPException(status_code=403, detail=str(e))
    
    return {
        "allowed": allowed,
        "decision": decision.dict()
    }

def start():
    """Entry point for the webhook server."""
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run(app, host=host, port=port)

if __name__ == "__main__":
    start()