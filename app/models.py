from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime

class PipelineRun(BaseModel):
    id: str
    status: str = Field(default="pending")  # pending|running|failed|succeeded
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    logs: list[str] = Field(default_factory=list)

class TestResult(BaseModel):
    test_name: str
    status: str  # passed|failed|error|skipped
    output: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class DeploymentSpec(BaseModel):
    image_uri: str
    env_vars: Dict[str, str] = Field(default_factory=dict)
    service_name: str
    version: str = "latest"

class TriggerResponse(BaseModel):
    run_id: str
    status: str

class StatusResponse(BaseModel):
    run: PipelineRun
