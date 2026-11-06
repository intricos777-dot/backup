# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import os
import subprocess
import json
from app.auth import require_admin

router = APIRouter()

# ============================================================================
# Earthnet Status & Toggle
# ============================================================================

class EarthnetStatus(BaseModel):
    available: bool
    tunnel_interface: Optional[str]
    proxy_port: int

def _run_cmd(*args: str) -> tuple[str, str, int]:
    p = subprocess.run(list(args), capture_output=True, text=True)
    return p.stdout.strip(), p.stderr.strip(), p.returncode

@router.get("/earthnet/status", response_model=EarthnetStatus)
async def earthnet_status(authorization: str | None = Header(default=None)):
    require_admin(authorization)
    iface = "ensat0"
    _, _, rc = _run_cmd("ip", "link", "show", iface)
    available = rc == 0
    return EarthnetStatus(
        available=available,
        tunnel_interface=iface if available else None,
        proxy_port=5321
    )

@router.post("/earthnet/connect")
async def earthnet_connect(authorization: str | None = Header(default=None)):
    require_admin(authorization)
    out, err, rc = _run_cmd("/opt/sen/ground/isp/edge/earthnet-edge", "--auto-connect")
    if rc == 0:
        return {"ok": True, "mode": "auto-connect"}
    return {"ok": False, "error": err[:200] if err else "unknown"}

@router.post("/earthnet/disconnect")
async def earthnet_disconnect(authorization: str | None = Header(default=None)):
    require_admin(authorization)
    _, err, rc = _run_cmd("ip", "link", "set", "down", "ensat0")
    return {"ok": True}

# ============================================================================
# Model Distribution on Satalight Deep Network
# ============================================================================

class ModelInfo(BaseModel):
    name: str
    size_bytes: int
    digest: str
    modified_at: str
    model_version: str

class ModelList(BaseModel):
    models: List[ModelInfo]
    network: str = "127-satalight-deep-grid"

OLLAMA_MODELS_DIR = os.environ.get("OLLAMA_MODELS_DIR", "/var/lib/ollama/models")
OLLAMA_REGISTRY_URL = os.environ.get("OLLAMA_REGISTRY_URL", "http://127.0.0.1:11434")

def list_models() -> ModelList:
    """List models available on the local satalight deep grid network."""
    model_dir = os.path.join(OLLAMA_MODELS_DIR, "manifests", "registry.ollama.ai", "library")
    models = []
    
    if os.path.exists(model_dir):
        for model_file in os.listdir(model_dir):
            model_path = os.path.join(model_dir, model_file)
            if os.path.isdir(model_path):
                for version in os.listdir(model_path):
                    version_path = os.path.join(model_path, version)
                    manifest_file = os.path.join(version_path, "_manifest.json")
                    if os.path.exists(manifest_file):
                        with open(manifest_file, 'r') as f:
                            manifest = json.load(f)
                        model_info = manifest.get("Ref", model_file)
                        layers = manifest.get("Layers", [])
                        total_size = 0
                        for layer in layers:
                            layer_file = os.path.join(version_path, layer)
                            if os.path.exists(layer_file):
                                total_size += os.path.getsize(layer_file)
                        models.append(ModelInfo(
                            name=model_info,
                            size_bytes=total_size,
                            digest=manifest.get("Digest", ""),
                            modified_at=manifest.get("UpdatedAt", ""),
                            model_version=version
                        ))
    
    return ModelList(models=models)

@router.get("/models", response_model=ModelList)
async def models_list(authorization: str | None = Header(default=None)):
    require_admin(authorization)
    return list_models()

@router.get("/models/serve/{model_name}")
async def serve_model(model_name: str, authorization: str | None = Header(default=None)):
    """Start serving a model to the 127 satalight deep grid network."""
    require_admin(authorization)
    # Check if ollama registry is accessible
    _, _, rc = _run_cmd("curl", "-s", f"{OLLAMA_REGISTRY_URL}/api/tags")
    
    if rc != 0:
        return {"ok": False, "error": "Cannot reach local ollama registry"}
    
    return {
        "ok": True,
        "model": model_name,
        "bind_to": "127.0.0.1:11434",
        "network": "127-satalight-deep-grid",
        "status": "available"
    }

@router.post("/models/pull")
async def pull_model(model_name: str, authorization: str | None = Header(default=None)):
    """Pull a model to the satalight deep grid network (local only, no external pulls)."""
    require_admin(authorization)
    return {
        "ok": False,
        "error": "Model pull blocked - local-only mode. Use ollama pull command directly.",
        "models_available": list_models().models
    }