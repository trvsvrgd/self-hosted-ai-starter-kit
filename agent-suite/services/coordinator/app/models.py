from enum import Enum
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class AgentStatus(str, Enum):
    idle = "idle"
    busy = "busy"
    error = "error"


class Agent(BaseModel):
    agent_id: str = Field(..., min_length=1)
    display_name: str = Field(..., min_length=1)
    status: AgentStatus = AgentStatus.idle
    last_error: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class DispatchRequest(BaseModel):
    agent_id: str = Field(..., min_length=1)
    task: str = Field(..., min_length=1)
    payload: Dict[str, Any] = Field(default_factory=dict)


class DispatchResponse(BaseModel):
    accepted: bool
    message: str
    n8n_response: Optional[Dict[str, Any]] = None
