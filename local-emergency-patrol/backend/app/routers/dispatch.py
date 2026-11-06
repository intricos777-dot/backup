# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.routers.incidents import DB as incident_db
from app.routers.patrols import DB as patrol_db
from app.services.dispatch import find_nearest

router = APIRouter()


class DispatchRequest(BaseModel):
    incident_id: str


class DispatchResponse(BaseModel):
    incident_id: str
    patrol_id: str | None
    responder_id: str | None
    status: str
    message: str


@router.post("", response_model=DispatchResponse)
async def dispatch(request: DispatchRequest):
    incident = incident_db.get(request.incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")

    if incident.status != "open":
        return DispatchResponse(
            incident_id=incident.id,
            patrol_id=incident.assigned_to,
            responder_id=None,
            status=incident.status,
            message="Incident is not open for dispatch",
        )

    from app.routers.incidents import Incident
    nearest = find_nearest(incident, list(patrol_db.values()))

    if nearest is None:
        return DispatchResponse(
            incident_id=incident.id,
            patrol_id=None,
            responder_id=None,
            status="open",
            message="No active patrol available in town",
        )

    # Mark the patrol as active and assign the responder
    if hasattr(nearest, "status"):
        nearest.status = "active"
    incident.status = "dispatched"
    incident.assigned_to = nearest.responder_id

    return DispatchResponse(
        incident_id=incident.id,
        patrol_id=nearest.id,
        responder_id=nearest.responder_id,
        status=incident.status,
        message=f"Dispatched responder {nearest.responder_id} on patrol {nearest.id}",
    )
