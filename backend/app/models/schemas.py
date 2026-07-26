"""Pydantic schemas for request/response models."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class UserRole(str, Enum):
    MANAGER = "manager"
    EMPLOYEE = "employee"
    EXECUTIVE = "executive"


class QueryRequest(BaseModel):
    """Incoming user query request."""
    query: str = Field(..., min_length=1, max_length=2000, description="User's natural language query")
    session_id: Optional[str] = Field(None, description="Session ID for conversation continuity")
    role: UserRole = Field(default=UserRole.MANAGER, description="User role for response tailoring")


class InsightItem(BaseModel):
    """A single insight extracted from analysis."""
    category: str = Field(..., description="Category: risk, trend, anomaly, recommendation")
    title: str
    description: str
    severity: Optional[str] = Field(None, description="low, medium, high, critical")
    metric_value: Optional[float] = None
    metric_label: Optional[str] = None


class ProjectHealth(BaseModel):
    """Health score for a single project."""
    project_name: str
    health_score: float = Field(..., ge=0, le=100)
    status: str  # on_track, at_risk, critical, completed
    sprint_velocity: Optional[float] = None
    budget_utilization: Optional[float] = None
    team_utilization: Optional[float] = None
    risks: list[str] = []
    recommendations: list[str] = []


class KPISummary(BaseModel):
    """Key performance indicators summary."""
    total_projects: int
    on_track: int
    at_risk: int
    critical: int
    avg_health_score: float
    avg_velocity: float
    total_team_members: int


class AgentResponse(BaseModel):
    """Complete response from the agent system."""
    answer: str
    insights: list[InsightItem] = []
    projects: list[ProjectHealth] = []
    kpi_summary: Optional[KPISummary] = None
    report_html: Optional[str] = None
    session_id: str
    processing_time: float
    agents_used: list[str] = []
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class StreamChunk(BaseModel):
    """A single chunk for streaming responses."""
    type: str  # "token", "insight", "kpi", "project", "report", "done", "error"
    content: str
    metadata: Optional[dict] = None


class ConversationMessage(BaseModel):
    """A single message in conversation history."""
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Optional[dict] = None
