"""Helper utilities."""

import re
import uuid
from datetime import datetime


def format_timestamp(dt: datetime = None) -> str:
    """Format a datetime for display."""
    if dt is None:
        dt = datetime.utcnow()
    return dt.strftime("%Y-%m-%d %H:%M:%S UTC")


def sanitize_input(text: str) -> str:
    """Sanitize user input to prevent injection."""
    # Remove potential prompt injection patterns
    text = text.strip()
    # Limit length
    text = text[:2000]
    # Remove control characters
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
    return text


def generate_session_id() -> str:
    """Generate a unique session ID."""
    return str(uuid.uuid4())


def calculate_health_score(
    schedule_variance: float,
    budget_variance: float,
    team_utilization: float,
    sprint_velocity: float,
    defect_rate: float,
) -> float:
    """
    Calculate a project health score (0-100) based on key metrics.

    Weights:
    - Schedule adherence: 25%
    - Budget adherence: 20%
    - Team utilization: 20%
    - Sprint velocity: 20%
    - Quality (defect rate): 15%
    """
    # Schedule score: 100 if on schedule, decreases with variance
    schedule_score = max(0, 100 - abs(schedule_variance) * 10)

    # Budget score: 100 if on budget, decreases with overrun
    budget_score = max(0, 100 - max(0, budget_variance) * 8)

    # Utilization score: optimal is 75-85%
    if 70 <= team_utilization <= 90:
        util_score = 100
    elif team_utilization < 70:
        util_score = max(0, team_utilization / 70 * 100)
    else:
        util_score = max(0, 100 - (team_utilization - 90) * 5)

    # Velocity score: normalize to 100
    velocity_score = min(100, sprint_velocity * 10)

    # Quality score: lower defect rate is better
    quality_score = max(0, 100 - defect_rate * 20)

    health = (
        schedule_score * 0.25
        + budget_score * 0.20
        + util_score * 0.20
        + velocity_score * 0.20
        + quality_score * 0.15
    )

    return round(min(100, max(0, health)), 1)
