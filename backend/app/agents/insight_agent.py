"""Insight Agent: Analyzes data to detect risks, trends, and anomalies."""

import logging
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from app.core.config import settings
from app.utils.helpers import calculate_health_score
from app.utils.natural_fallback import (
    build_fallback_insight_items,
    build_health_scores_from_projects,
    compute_portfolio_kpis,
)

logger = logging.getLogger("delivery_agent")

INSIGHT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an expert delivery management analyst. Analyze the provided project data and generate actionable insights.

You MUST respond with valid JSON containing:
{{
  "health_scores": [
    {{
      "project_name": "...",
      "health_score": 0-100,
      "status": "on_track|at_risk|critical|completed",
      "sprint_velocity": float,
      "budget_utilization": float,
      "team_utilization": float,
      "risks": ["risk1", "risk2"],
      "recommendations": ["rec1", "rec2"]
    }}
  ],
  "insights": [
    {{
      "category": "risk|trend|anomaly|recommendation",
      "title": "...",
      "description": "...",
      "severity": "low|medium|high|critical",
      "metric_value": float or null,
      "metric_label": "..." or null
    }}
  ],
  "kpi_summary": {{
    "total_projects": int,
    "on_track": int,
    "at_risk": int,
    "critical": int,
    "avg_health_score": float,
    "avg_velocity": float,
    "total_team_members": int
  }}
}}

User role: {role}
- If manager: focus on project-level metrics, team performance, and actionable recommendations
- If employee: focus on sprint tasks, blockers, and individual contributions
- If executive: focus on portfolio-level KPIs, budget, and strategic risks

Be specific with numbers. Reference actual project names and data points.
"""),
    ("human", """Analyze this data for the query: "{query}"

Project Data:
{project_data}

Sprint Data:
{sprint_data}

Timesheet Data:
{timesheet_data}

Additional Context:
{context}""")
])


class InsightAgent:
    """Analyzes project data and generates structured insights."""

    def __init__(self):
        self.llm = ChatGroq(
            api_key=settings.GROQ_API_KEY,
            model_name=settings.GROQ_MODEL,
            temperature=0.1,
            max_tokens=settings.GROQ_MAX_TOKENS,
        )
        self.parser = JsonOutputParser()
        self.chain = INSIGHT_PROMPT | self.llm | self.parser
        logger.info("InsightAgent initialized")

    async def analyze(self, query: str, data: dict, role: str = "manager") -> dict:
        """Analyze retrieved data and generate insights."""
        try:
            # Prepare data strings
            projects_str = self._format_projects(data.get("projects", []))
            sprints_str = self._format_sprints(data.get("sprints", []))
            timesheets_str = self._format_timesheets(data.get("timesheets", []))
            context = data.get("query_context", "")

            result = await self.chain.ainvoke({
                "query": query,
                "role": role,
                "project_data": projects_str,
                "sprint_data": sprints_str,
                "timesheet_data": timesheets_str,
                "context": context,
            })

            # Enrich with calculated health scores
            result = self._enrich_health_scores(result, data.get("projects", []))

            logger.info(f"Generated {len(result.get('insights', []))} insights")
            return result

        except Exception as e:
            logger.error(f"Insight analysis failed: {e}")
            return self._generate_fallback_insights(data)

    def _format_projects(self, projects: list[dict]) -> str:
        lines = []
        for p in projects[:15]:  # Limit to prevent token overflow
            lines.append(
                f"- {p.get('project_name', 'N/A')} | Status: {p.get('status')} | "
                f"Priority: {p.get('priority')} | Completion: {p.get('completion_pct')}% | "
                f"Budget: ${p.get('budget')} (Spent: ${p.get('spent')}) | "
                f"Schedule Var: {p.get('schedule_variance')}d | "
                f"Budget Var: {p.get('budget_variance')}% | "
                f"Risk: {p.get('risk_level')} | Team: {p.get('team_size')} | "
                f"Velocity: {p.get('sprint_velocity')} | Util: {p.get('team_utilization')}%"
            )
        return "\n".join(lines) or "No project data available"

    def _format_sprints(self, sprints: list[dict]) -> str:
        lines = []
        for s in sprints[:10]:
            blockers = ", ".join(s.get("blockers", [])) or "None"
            lines.append(
                f"- {s.get('sprint_name')} ({s.get('project_id')}) | "
                f"Points: {s.get('completed_points')}/{s.get('planned_points')} | "
                f"Carried: {s.get('carried_over')} | Blockers: {blockers}"
            )
        return "\n".join(lines) or "No sprint data available"

    def _format_timesheets(self, timesheets: list[dict]) -> str:
        # Aggregate by project
        project_stats = {}
        for t in timesheets:
            pid = t.get("project_id", "unknown")
            if pid not in project_stats:
                project_stats[pid] = {"hours": 0, "overtime": 0, "members": 0}
            project_stats[pid]["hours"] += float(t.get("hours_actual", 0))
            project_stats[pid]["overtime"] += float(t.get("overtime_hours", 0))
            project_stats[pid]["members"] += 1

        lines = []
        for pid, stats in project_stats.items():
            lines.append(
                f"- {pid}: {stats['hours']}h worked | {stats['overtime']}h overtime | "
                f"{stats['members']} members"
            )
        return "\n".join(lines) or "No timesheet data available"

    def _enrich_health_scores(self, result: dict, projects: list[dict]) -> dict:
        """Enrich LLM results with calculated health scores."""
        for project in projects:
            try:
                calculated_score = calculate_health_score(
                    schedule_variance=float(project.get("schedule_variance", 0)),
                    budget_variance=float(project.get("budget_variance", 0)),
                    team_utilization=float(project.get("team_utilization", 75)),
                    sprint_velocity=float(project.get("sprint_velocity", 7)),
                    defect_rate=float(project.get("defect_rate", 1)),
                )
                # Update matching health score in result
                for hs in result.get("health_scores", []):
                    if hs.get("project_name", "").lower() == project.get("project_name", "").lower():
                        hs["health_score"] = calculated_score
            except (ValueError, TypeError):
                continue
        return result

    def _generate_fallback_insights(self, data: dict) -> dict:
        """Rich, data-grounded insights when the Groq insight chain fails."""
        projects = data.get("projects", [])
        kpi = compute_portfolio_kpis(projects)
        health_scores = build_health_scores_from_projects(projects)
        insights = build_fallback_insight_items(projects, kpi)
        return {
            "health_scores": health_scores,
            "insights": insights,
            "kpi_summary": kpi,
            "fallback_mode": True,
        }
