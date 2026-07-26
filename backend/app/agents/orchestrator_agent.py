"""Orchestrator Agent: Central brain that coordinates all agents."""

import logging
import time
from typing import AsyncGenerator

from app.core.config import settings
from app.core.exceptions import OrchestrationError
from app.models.schemas import AgentResponse, StreamChunk
from app.utils.helpers import generate_session_id

from .intake_agent import IntakeAgent
from .data_retrieval_agent import DataRetrievalAgent
from .insight_agent import InsightAgent
from .report_agent import ReportAgent

logger = logging.getLogger("delivery_agent")


class OrchestratorAgent:
    """
    Central orchestrator implementing Perception → Planning → Action → Reflection loop.

    Flow:
    1. PERCEPTION: Intake agent parses user query
    2. PLANNING: Determine which agents/tools to invoke
    3. ACTION: Execute data retrieval, analysis, and report generation
    4. REFLECTION: Validate output quality, retry if needed
    """

    def __init__(self):
        self.intake_agent = IntakeAgent()
        self.data_agent = DataRetrievalAgent()
        self.insight_agent = InsightAgent()
        self.report_agent = ReportAgent()
        self.max_retries = 2
        logger.info("OrchestratorAgent initialized — all sub-agents ready")

    async def process_query(
        self, query: str, session_id: str = None, role: str = "manager"
    ) -> AgentResponse:
        """Process a user query through the full agent pipeline."""
        start_time = time.time()
        session_id = session_id or generate_session_id()
        agents_used = []

        try:
            # === PHASE 1: PERCEPTION ===
            logger.info("=== PHASE 1: PERCEPTION ===")
            parsed_intent = await self.intake_agent.parse_query(query, role)
            agents_used.append("IntakeAgent")
            logger.info(f"Intent: {parsed_intent.get('intent')} | Confidence: {parsed_intent.get('confidence')}")

            # === PHASE 2: PLANNING ===
            logger.info("=== PHASE 2: PLANNING ===")
            execution_plan = self._create_execution_plan(parsed_intent)
            logger.info(f"Execution plan: {execution_plan}")

            # === PHASE 3: ACTION ===
            logger.info("=== PHASE 3: ACTION ===")

            # Step 3a: Data Retrieval
            data = await self.data_agent.retrieve_data(parsed_intent)
            agents_used.append("DataRetrievalAgent")

            # Step 3b: Insight Analysis
            analysis = await self.insight_agent.analyze(query, data, role)
            agents_used.append("InsightAgent")

            # Step 3c: Report Generation
            answer = await self.report_agent.generate_response(query, analysis, role)
            agents_used.append("ReportAgent")

            # Step 3d: HTML Report (if requested)
            report_html = None
            if execution_plan.get("generate_html_report"):
                report_html = await self.report_agent.generate_html_report(query, analysis)

            # === PHASE 4: REFLECTION ===
            logger.info("=== PHASE 4: REFLECTION ===")
            answer, analysis = await self._reflect_and_refine(
                query, answer, analysis, data, role
            )

            processing_time = round(time.time() - start_time, 2)
            logger.info(f"Query processed in {processing_time}s using {len(agents_used)} agents")

            return AgentResponse(
                answer=answer,
                insights=[self._parse_insight(i) for i in analysis.get("insights", [])],
                projects=[self._parse_project_health(p) for p in analysis.get("health_scores", [])],
                kpi_summary=self._parse_kpi(analysis.get("kpi_summary")),
                report_html=report_html,
                session_id=session_id,
                processing_time=processing_time,
                agents_used=agents_used,
            )

        except Exception as e:
            logger.exception("Orchestration failed: %s", e)
            processing_time = round(time.time() - start_time, 2)
            return AgentResponse(
                answer=(
                    "Something went wrong while running the full analysis pipeline. "
                    "Your delivery data files are still on the server—please try again in a moment. "
                    "If this keeps happening, check that `GROQ_API_KEY` is set in `backend/.env` and that "
                    "you are not over the provider’s rate limits."
                ),
                session_id=session_id,
                processing_time=processing_time,
                agents_used=agents_used,
            )

    async def process_query_stream(
        self, query: str, session_id: str = None, role: str = "manager"
    ) -> AsyncGenerator[str, None]:
        """Process query with streaming response."""
        session_id = session_id or generate_session_id()

        try:
            # Perception
            parsed_intent = await self.intake_agent.parse_query(query, role)

            # Data retrieval
            data = await self.data_agent.retrieve_data(parsed_intent)

            # Analysis
            analysis = await self.insight_agent.analyze(query, data, role)

            # Stream insights as JSON
            import json
            if analysis.get("kpi_summary"):
                yield f"data: {json.dumps({'type': 'kpi', 'content': analysis['kpi_summary']})}\n\n"

            for project in analysis.get("health_scores", []):
                yield f"data: {json.dumps({'type': 'project', 'content': project})}\n\n"

            for insight in analysis.get("insights", []):
                yield f"data: {json.dumps({'type': 'insight', 'content': insight})}\n\n"

            # Stream text response
            async for token in self.report_agent.generate_streaming_response(query, analysis, role):
                yield f"data: {json.dumps({'type': 'token', 'content': token})}\n\n"

            yield f"data: {json.dumps({'type': 'done', 'content': ''})}\n\n"

        except Exception as e:
            logger.error(f"Streaming failed: {e}")
            import json
            yield f"data: {json.dumps({'type': 'error', 'content': str(e)})}\n\n"

    def _create_execution_plan(self, parsed_intent: dict) -> dict:
        """Create an execution plan based on parsed intent."""
        intent = parsed_intent.get("intent", "general_query")
        output_format = parsed_intent.get("output_format", "summary")

        plan = {
            "retrieve_data": True,
            "analyze_insights": True,
            "generate_response": True,
            "generate_html_report": output_format in ("report", "detailed"),
        }

        if intent == "report_generation":
            plan["generate_html_report"] = True

        return plan

    async def _reflect_and_refine(
        self, query: str, answer: str, analysis: dict, data: dict, role: str
    ) -> tuple[str, dict]:
        """Reflection phase: validate and potentially refine the output."""
        # Avoid a second Groq call (often fails the same way); use data-grounded copy instead
        if len(answer.strip()) < 80:
            logger.warning("Response too short — substituting natural data-grounded narrative")
            answer = self.report_agent._generate_fallback_response(query, analysis)

        # Validate insights exist
        if not analysis.get("insights") and data.get("projects"):
            logger.warning("No insights generated, using fallback...")
            analysis = self.insight_agent._generate_fallback_insights(data)

        return answer, analysis

    def _parse_insight(self, raw: dict) -> dict:
        """Parse a raw insight dict into the expected schema format."""
        from app.models.schemas import InsightItem
        try:
            return InsightItem(
                category=raw.get("category", "recommendation"),
                title=raw.get("title", "Insight"),
                description=raw.get("description", ""),
                severity=raw.get("severity"),
                metric_value=raw.get("metric_value"),
                metric_label=raw.get("metric_label"),
            )
        except Exception:
            return InsightItem(
                category="recommendation",
                title="General Insight",
                description=str(raw),
            )

    def _parse_project_health(self, raw: dict) -> dict:
        """Parse a raw project health dict."""
        from app.models.schemas import ProjectHealth
        try:
            return ProjectHealth(
                project_name=raw.get("project_name", "Unknown"),
                health_score=float(raw.get("health_score", 0)),
                status=raw.get("status", "unknown"),
                sprint_velocity=raw.get("sprint_velocity"),
                budget_utilization=raw.get("budget_utilization"),
                team_utilization=raw.get("team_utilization"),
                risks=raw.get("risks", []),
                recommendations=raw.get("recommendations", []),
            )
        except Exception:
            return ProjectHealth(
                project_name=raw.get("project_name", "Unknown"),
                health_score=0,
                status="unknown",
            )

    def _parse_kpi(self, raw: dict) -> dict:
        """Parse KPI summary."""
        if not raw:
            return None
        from app.models.schemas import KPISummary
        try:
            return KPISummary(
                total_projects=int(raw.get("total_projects", 0)),
                on_track=int(raw.get("on_track", 0)),
                at_risk=int(raw.get("at_risk", 0)),
                critical=int(raw.get("critical", 0)),
                avg_health_score=float(raw.get("avg_health_score", 0)),
                avg_velocity=float(raw.get("avg_velocity", 0)),
                total_team_members=int(raw.get("total_team_members", 0)),
            )
        except Exception:
            return None
