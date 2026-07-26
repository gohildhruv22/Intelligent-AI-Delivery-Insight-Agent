"""API routes for the Delivery Insight Agent."""

import logging
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse

from app.models.schemas import QueryRequest, AgentResponse
from app.agents.orchestrator_agent import OrchestratorAgent
from app.memory.conversation_memory import ConversationMemoryManager
from app.utils.data_loader import DataLoader
from app.utils.helpers import generate_session_id, calculate_health_score

logger = logging.getLogger("delivery_agent")

router = APIRouter()

# Singleton instances
_orchestrator: OrchestratorAgent = None
_memory: ConversationMemoryManager = None
_data_loader: DataLoader = None


def get_orchestrator() -> OrchestratorAgent:
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = OrchestratorAgent()
    return _orchestrator


def get_memory() -> ConversationMemoryManager:
    global _memory
    if _memory is None:
        _memory = ConversationMemoryManager()
    return _memory


def get_data_loader() -> DataLoader:
    global _data_loader
    if _data_loader is None:
        _data_loader = DataLoader()
    return _data_loader


def _apply_health_scores(projects: list[dict]) -> None:
    for p in projects:
        try:
            p["health_score"] = calculate_health_score(
                schedule_variance=float(p.get("schedule_variance", 0)),
                budget_variance=float(p.get("budget_variance", 0)),
                team_utilization=float(p.get("team_utilization", 75)),
                sprint_velocity=float(p.get("sprint_velocity", 7)),
                defect_rate=float(p.get("defect_rate", 1)),
            )
        except (ValueError, TypeError):
            p["health_score"] = 0


def _normalize_sprints_raw(raw) -> list:
    if isinstance(raw, dict) and "sprints" in raw:
        sprints = raw["sprints"]
    else:
        sprints = raw
    if not isinstance(sprints, list):
        return []
    return sprints


@router.get("/dashboard-data")
async def get_dashboard_data():
    """Projects + sprints in one response (single round-trip for the UI)."""
    try:
        loader = get_data_loader()
        projects = loader.get_all_projects()
        _apply_health_scores(projects)
        raw = loader.load_json("sprints.json")
        sprints = _normalize_sprints_raw(raw)
        return {
            "projects": projects,
            "sprints": sprints,
            "count_projects": len(projects),
            "count_sprints": len(sprints),
        }
    except Exception as e:
        logger.exception("get_dashboard_data failed")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/query", response_model=AgentResponse)
async def process_query(request: QueryRequest):
    """Process a natural language query through the agent system."""
    try:
        orchestrator = get_orchestrator()
        memory = get_memory()

        session_id = request.session_id or generate_session_id()

        # Store user message in memory
        memory.add_message(session_id, "user", request.query)

        # Process through orchestrator
        response = await orchestrator.process_query(
            query=request.query,
            session_id=session_id,
            role=request.role.value,
        )

        # Store assistant response in memory
        memory.add_message(session_id, "assistant", response.answer)

        return response

    except Exception as e:
        logger.error(f"Query processing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/query/stream")
async def process_query_stream(request: QueryRequest):
    """Process query with streaming response."""
    try:
        orchestrator = get_orchestrator()
        memory = get_memory()

        session_id = request.session_id or generate_session_id()
        memory.add_message(session_id, "user", request.query)

        return StreamingResponse(
            orchestrator.process_query_stream(
                query=request.query,
                session_id=session_id,
                role=request.role.value,
            ),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Session-Id": session_id,
            },
        )

    except Exception as e:
        logger.error(f"Stream processing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/projects")
async def get_projects():
    """Get all project data with calculated health scores."""
    try:
        loader = get_data_loader()
        projects = loader.get_all_projects()
        _apply_health_scores(projects)
        return {"projects": projects, "count": len(projects)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/projects/{project_name}")
async def get_project(project_name: str):
    """Get details for a specific project."""
    loader = get_data_loader()
    project = loader.get_project_by_name(project_name)
    if not project:
        raise HTTPException(status_code=404, detail=f"Project '{project_name}' not found")
    return project


@router.get("/sprints")
async def get_sprints():
    """Get all sprint data."""
    try:
        loader = get_data_loader()
        raw = loader.load_json("sprints.json")
        sprints = _normalize_sprints_raw(raw)
        return {"sprints": sprints, "count": len(sprints)}
    except Exception as e:
        logger.exception("get_sprints failed")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/timesheets")
async def get_timesheets():
    """Get all timesheet data."""
    try:
        loader = get_data_loader()
        timesheets = loader.get_all_timesheets()
        return {"timesheets": timesheets, "count": len(timesheets)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions")
async def get_sessions():
    """Get all active conversation sessions."""
    memory = get_memory()
    return {"sessions": memory.get_all_sessions()}


@router.get("/sessions/{session_id}/history")
async def get_session_history(session_id: str):
    """Get conversation history for a session."""
    memory = get_memory()
    history = memory.get_history(session_id)
    return {
        "session_id": session_id,
        "messages": [
            {"role": m.role, "content": m.content, "timestamp": m.timestamp.isoformat()}
            for m in history
        ],
    }


@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    """Delete a conversation session."""
    memory = get_memory()
    memory.delete_session(session_id)
    return {"message": f"Session {session_id} deleted"}


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Intelligent Delivery Insight Agent",
        "version": "1.0.0",
    }
