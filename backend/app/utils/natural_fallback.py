"""Human-sounding, data-grounded copy when the LLM (Groq) is unavailable or fails."""

from __future__ import annotations

import re
from typing import Any

from app.utils.helpers import calculate_health_score


def _risk_bucket(project: dict) -> str:
    """Exclusive bucket per project so KPI rows sum to total_projects."""
    rl = (project.get("risk_level") or "").lower().strip()
    st = (project.get("status") or "").lower().strip()
    if rl == "critical":
        return "critical"
    if rl == "high":
        return "at_risk"
    if rl == "medium" or st == "on_hold":
        return "at_risk"
    if st == "completed" or rl == "low":
        return "on_track"
    if rl in ("", "unknown"):
        return "at_risk"
    return "on_track"


def compute_portfolio_kpis(projects: list[dict]) -> dict[str, Any]:
    """KPI counts that always reconcile: on_track + at_risk + critical == len(projects)."""
    total = len(projects)
    on_track = at_risk = critical = 0
    for p in projects:
        b = _risk_bucket(p)
        if b == "critical":
            critical += 1
        elif b == "at_risk":
            at_risk += 1
        else:
            on_track += 1
    avg_h = 0.0
    avg_v = 0.0
    if projects:
        scores = []
        vels = []
        for p in projects:
            try:
                scores.append(
                    calculate_health_score(
                        float(p.get("schedule_variance", 0) or 0),
                        float(p.get("budget_variance", 0) or 0),
                        float(p.get("team_utilization", 75) or 75),
                        float(p.get("sprint_velocity", 7) or 7),
                        float(p.get("defect_rate", 1) or 1),
                    )
                )
            except (TypeError, ValueError):
                continue
            try:
                vels.append(float(p.get("sprint_velocity", 0) or 0))
            except (TypeError, ValueError):
                pass
        avg_h = round(sum(scores) / len(scores), 1) if scores else 0.0
        avg_v = round(sum(vels) / len(vels), 1) if vels else 0.0
    team = 0
    for p in projects:
        try:
            team += int(p.get("team_size", 0) or 0)
        except (TypeError, ValueError):
            pass
    return {
        "total_projects": total,
        "on_track": on_track,
        "at_risk": at_risk,
        "critical": critical,
        "avg_health_score": avg_h,
        "avg_velocity": avg_v,
        "total_team_members": team,
    }


def build_health_scores_from_projects(projects: list[dict]) -> list[dict]:
    """Structured rows for API/UI when the insight LLM did not run."""
    out: list[dict] = []
    for p in projects:
        try:
            hs = calculate_health_score(
                float(p.get("schedule_variance", 0) or 0),
                float(p.get("budget_variance", 0) or 0),
                float(p.get("team_utilization", 75) or 75),
                float(p.get("sprint_velocity", 7) or 7),
                float(p.get("defect_rate", 1) or 1),
            )
        except (TypeError, ValueError):
            hs = 0.0
        rl = (p.get("risk_level") or "unknown").lower()
        if rl == "critical":
            status = "critical"
        elif rl in ("high", "medium") or (p.get("status") or "").lower() == "on_hold":
            status = "at_risk"
        elif (p.get("status") or "").lower() == "completed":
            status = "completed"
        else:
            status = "on_track"
        try:
            spent = float(p.get("spent", 0) or 0)
            budget = float(p.get("budget", 1) or 1)
            budget_util = min(100.0, round(100.0 * spent / budget, 1)) if budget else 0.0
        except (TypeError, ValueError):
            budget_util = 0.0
        try:
            tu = float(p.get("team_utilization", 0) or 0)
        except (TypeError, ValueError):
            tu = 0.0
        try:
            sv = float(p.get("sprint_velocity", 0) or 0)
        except (TypeError, ValueError):
            sv = 0.0
        risks: list[str] = []
        if rl in ("high", "critical"):
            risks.append(f"Elevated delivery risk ({rl})")
        try:
            if float(p.get("budget_variance", 0) or 0) > 10:
                risks.append("Budget variance is above comfort zone")
        except (TypeError, ValueError):
            pass
        recs: list[str] = []
        if status == "at_risk":
            recs.append("Review scope and dependencies with the team this week")
        if status == "critical":
            recs.append("Escalate to leadership and stabilize scope or timeline")
        out.append(
            {
                "project_name": p.get("project_name", "Unknown"),
                "health_score": hs,
                "status": status,
                "sprint_velocity": sv,
                "budget_utilization": budget_util,
                "team_utilization": tu,
                "risks": risks or ["Monitor trends in the next sprint"],
                "recommendations": recs or ["Keep current execution rhythm"],
            }
        )
    return out


def build_fallback_insight_items(projects: list[dict], kpi: dict) -> list[dict]:
    """Several concrete insights so the UI does not feel empty."""
    items: list[dict] = []
    at_risk = [p for p in projects if _risk_bucket(p) == "at_risk"]
    crit = [p for p in projects if _risk_bucket(p) == "critical"]
    if crit:
        names = ", ".join(p.get("project_name", "") for p in crit[:5])
        extra = len(crit) - 5
        tail = f" (+{extra} more)" if extra > 0 else ""
        items.append(
            {
                "category": "risk",
                "title": "Critical attention",
                "description": f"These initiatives need executive focus right now: {names}{tail}.",
                "severity": "critical",
                "metric_value": len(crit),
                "metric_label": "critical projects",
            }
        )
    if at_risk:
        names = ", ".join(p.get("project_name", "") for p in at_risk[:4])
        items.append(
            {
                "category": "risk",
                "title": "Watch list",
                "description": f"Medium/high risk or on-hold work includes: {names}"
                + ("…" if len(at_risk) > 4 else "")
                + ". Worth a checkpoint with owners.",
                "severity": "high",
                "metric_value": len(at_risk),
                "metric_label": "projects to watch",
            }
        )
    items.append(
        {
            "category": "trend",
            "title": "Portfolio pulse",
            "description": (
                f"Across {kpi.get('total_projects', 0)} projects, average health sits around "
                f"{kpi.get('avg_health_score', 0)} / 100 with roughly "
                f"{kpi.get('avg_velocity', 0)} story points per sprint on average—useful as a baseline."
            ),
            "severity": "low",
            "metric_value": kpi.get("avg_health_score"),
            "metric_label": "avg health",
        }
    )
    return items


def compose_natural_markdown(
    query: str,
    kpi: dict,
    insights: list[dict],
    health_scores: list[dict],
    intro_note: str | None = None,
) -> str:
    """Warm, conversational markdown — no raw stack traces or 'Error 429' wording."""
    q = (query or "").strip()
    intro = intro_note or (
        "I'm answering directly from your portfolio data right now so you still get a clear read "
        "even when the live AI service is busy or offline."
    )
    lines: list[str] = [
        f"Hi — {intro}",
        "",
        f"**You asked:** _{q}_",
        "",
        "### Snapshot",
        "",
        f"- **Projects in view:** {kpi.get('total_projects', 0)}",
        f"- **Looking healthy / steady:** {kpi.get('on_track', 0)}",
        f"- **Need attention:** {kpi.get('at_risk', 0)}",
        f"- **Critical:** {kpi.get('critical', 0)}",
        f"- **Approx. average health score:** {kpi.get('avg_health_score', 0)} / 100",
        f"- **Typical velocity:** ~{kpi.get('avg_velocity', 0)} points per sprint (portfolio average)",
        f"- **People booked across programs:** ~{kpi.get('total_team_members', 0)}",
        "",
        "_These buckets add up to the full portfolio so the counts stay consistent._",
        "",
    ]
    if insights:
        lines.append("### What stands out")
        lines.append("")
        for i in insights[:8]:
            title = i.get("title") or "Insight"
            desc = i.get("description") or ""
            lines.append(f"- **{title}** — {desc}")
        lines.append("")
    if health_scores:
        lines.append("### Quick project lens")
        lines.append("")
        for hs in sorted(
            health_scores,
            key=lambda x: float(x.get("health_score", 0) or 0),
        )[:8]:
            name = hs.get("project_name", "")
            score = hs.get("health_score", 0)
            st = hs.get("status", "")
            lines.append(f"- **{name}** — health **{score}** ({st})")
        lines.append("")
    lines.extend(
        [
            "### Next step",
            "",
            "If you want, ask for a specific project by name or say *sprint performance* and I’ll "
            "go deeper on velocity and blockers using the same data.",
            "",
        ]
    )
    return "\n".join(lines)


def simple_html_report_shell(markdownish_body: str) -> str:
    """Readable HTML when the HTML LLM is down — escape and light structure."""
    import html

    safe = html.escape(markdownish_body)
    paras = [p.strip() for p in re.split(r"\n{2,}", safe) if p.strip()]
    inner = "".join(f"<p style='margin:0 0 12px 0;line-height:1.5;color:#e2e8f0'>{p.replace(chr(10), '<br/>')}</p>" for p in paras)
    return (
        "<div style='font-family:system-ui,Segoe UI,sans-serif;max-width:720px;padding:16px;"
        "background:linear-gradient(145deg,#0f172a,#020617);border-radius:12px;border:1px solid #334155'>"
        f"{inner}</div>"
    )


def keyword_intent_hint(query: str) -> dict | None:
    """
    When Groq intent parsing fails, map common phrases to intents (conservative patterns).
    """
    q = (query or "").lower().strip()
    if not q:
        return None

    def pack(intent: str, fmt: str) -> dict:
        return {
            "intent": intent,
            "entities": {"scope": "all"},
            "filters": {},
            "output_format": fmt,
            "confidence": 0.82,
            "source": "keyword_fallback",
        }

    # Portfolio / health (avoid bare "health" which appears in many sentences)
    if re.search(
        r"\b(health of (our|my|the)?\s*projects?|portfolio health|project health|delivery health|"
        r"how\s+(healthy|are)|overall health)\b",
        q,
    ):
        return pack("project_health", "summary")

    if re.search(
        r"\b(at risk|which projects are|risk analysis|projects in trouble|critical projects)\b", q
    ):
        return pack("risk_analysis", "summary")

    if re.search(r"\b(sprint|velocity|blocker|burndown|iteration)\b", q):
        return pack("sprint_analysis", "summary")

    if re.search(r"\b(report|summarize|executive brief|summary report)\b", q):
        return pack("report_generation", "report")

    if re.search(r"\b(budget|spent|burn rate|cost overrun)\b", q):
        return pack("general_query", "summary")

    if re.search(r"\b(compare|versus|vs\.?)\b", q):
        return pack("comparison", "summary")

    return None
