"""Pydantic schemas for AI Gateway API."""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class Message(BaseModel):
    """Chat message."""
    role: str = Field(..., description="Message role (system, user, assistant)")
    content: str = Field(..., description="Message content")


class AIGatewayRequest(BaseModel):
    """Request to AI Gateway."""
    customer_id: str = Field(..., description="Customer identifier")
    job_id: Optional[str] = Field(None, description="Job identifier (auto-generated if not provided)")
    workflow_name: str = Field(..., description="Workflow name")
    task_id: Optional[str] = Field(None, description="Task identifier (auto-generated if not provided)")
    task_name: str = Field(..., description="Task name")
    provider: str = Field(..., description="Provider name (openai, anthropic, google)")
    model: str = Field(..., description="Model name")
    messages: List[Message] = Field(..., description="Chat messages")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")
    simulate_failure: Optional[bool] = Field(False, description="Simulate failure for demo purposes")


class Usage(BaseModel):
    """Token usage information."""
    input_tokens: int
    output_tokens: int


class AIGatewayResponse(BaseModel):
    """Response from AI Gateway."""
    request_id: str
    provider: str
    model: str
    output: Optional[str]
    usage: Usage
    receipt_id: str
    cost_estimate_usd: float
    latency_ms: int
    status: str  # 'success' or 'failed'
    error: Optional[str] = None
