"""LangChain tools for accessing project data."""

from langchain_core.tools import tool
from app.utils.data_loader import DataLoader

_loader = DataLoader()


@tool
def get_all_projects() -> str:
    """Get all project data including status, budget, team size, and risk levels."""
    projects = _loader.get_all_projects()
    lines = []
    for p in projects:
        lines.append(
            f"{p['project_name']} ({p['project_id']}): "
            f"Status={p['status']}, Priority={p['priority']}, "
            f"Completion={p['completion_pct']}%, Risk={p['risk_level']}, "
            f"Budget=${p['budget']} (Spent: ${p['spent']}), Team={p['team_size']}"
        )
    return "\n".join(lines)


@tool
def get_project_details(project_name: str) -> str:
    """Get detailed information about a specific project by name."""
    project = _loader.get_project_by_name(project_name)
    if not project:
        return f"Project '{project_name}' not found."
    return "\n".join(f"{k}: {v}" for k, v in project.items())


@tool
def get_at_risk_projects() -> str:
    """Get all projects with high or critical risk levels."""
    projects = _loader.get_all_projects()
    at_risk = [p for p in projects if p.get("risk_level") in ("high", "critical")]
    if not at_risk:
        return "No projects are currently at high or critical risk."
    lines = []
    for p in at_risk:
        lines.append(
            f"{p['project_name']}: Risk={p['risk_level']}, "
            f"Schedule Variance={p['schedule_variance']}d, "
            f"Budget Variance={p['budget_variance']}%, "
            f"Defect Rate={p['defect_rate']}"
        )
    return "\n".join(lines)


@tool
def get_sprint_data() -> str:
    """Get current sprint data for all projects."""
    sprints = _loader.get_all_sprints()
    lines = []
    for s in sprints:
        blockers = ", ".join(s.get("blockers", [])) or "None"
        lines.append(
            f"{s['sprint_name']} ({s['project_id']}): "
            f"Points={s['completed_points']}/{s['planned_points']}, "
            f"Carried Over={s['carried_over']}, Blockers: {blockers}"
        )
    return "\n".join(lines)


@tool
def get_timesheet_summary() -> str:
    """Get aggregated timesheet data by project."""
    timesheets = _loader.get_all_timesheets()
    project_stats = {}
    for t in timesheets:
        pid = t["project_id"]
        if pid not in project_stats:
            project_stats[pid] = {"hours": 0, "overtime": 0, "members": 0, "tasks_done": 0}
        project_stats[pid]["hours"] += float(t.get("hours_actual", 0))
        project_stats[pid]["overtime"] += float(t.get("overtime_hours", 0))
        project_stats[pid]["members"] += 1
        project_stats[pid]["tasks_done"] += int(t.get("tasks_completed", 0))

    lines = []
    for pid, stats in project_stats.items():
        lines.append(
            f"{pid}: {stats['hours']}h worked, {stats['overtime']}h overtime, "
            f"{stats['members']} members, {stats['tasks_done']} tasks completed"
        )
    return "\n".join(lines)


# Export as tool instances
ProjectDataTool = get_all_projects
SprintDataTool = get_sprint_data
TimesheetDataTool = get_timesheet_summary
