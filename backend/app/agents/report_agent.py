"""Report Generator Agent: Creates formatted HTML reports and summaries."""

import logging
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

from app.core.config import settings
from app.utils.natural_fallback import compose_natural_markdown, simple_html_report_shell

logger = logging.getLogger("delivery_agent")

REPORT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an expert report writer for delivery management.
Generate a well-structured, professional response based on the analysis results.

User role: {role}
- Manager: Provide actionable, detailed project-level analysis
- Employee: Focus on tasks, sprints, and personal impact areas
- Executive: High-level portfolio summary with strategic recommendations

Format your response in clear, readable markdown with:
- Executive summary (2-3 sentences)
- Key findings with bullet points
- Risk highlights with severity
- Actionable recommendations
- KPI highlights

Be concise but thorough. Use actual numbers and project names from the data.
Do NOT use generic filler. Every insight must reference specific data points."""),
    ("human", """Generate a response for this query: "{query}"

Analysis Results:
{analysis_results}

Health Scores:
{health_scores}

KPI Summary:
{kpi_summary}""")
])

HTML_REPORT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an expert HTML report generator. Create a clean, professional HTML report.
Use inline CSS for styling. Use a modern, clean design with:
- Professional color scheme (blues, grays)
- Clear typography
- Well-structured tables
- Status indicators with colored badges
- Section headers

Output ONLY the HTML content (no markdown code blocks). Start with a <div> tag."""),
    ("human", """Create an HTML report for:

Query: {query}
Analysis: {analysis_results}
Health Scores: {health_scores}
KPIs: {kpi_summary}""")
])


class ReportAgent:
    """Generates formatted reports and responses."""

    def __init__(self):
        self.llm = ChatGroq(
            api_key=settings.GROQ_API_KEY,
            model_name=settings.GROQ_MODEL,
            temperature=0.2,
            max_tokens=settings.GROQ_MAX_TOKENS,
        )
        self.report_chain = REPORT_PROMPT | self.llm
        self.html_chain = HTML_REPORT_PROMPT | self.llm
        logger.info("ReportAgent initialized")

    async def generate_response(self, query: str, analysis: dict, role: str = "manager") -> str:
        """Generate a natural language response."""
        try:
            result = await self.report_chain.ainvoke({
                "query": query,
                "role": role,
                "analysis_results": str(analysis.get("insights", [])),
                "health_scores": str(analysis.get("health_scores", [])),
                "kpi_summary": str(analysis.get("kpi_summary", {})),
            })
            return result.content
        except Exception as e:
            logger.warning("Report LLM unavailable — using data-grounded narrative: %s", e)
            return self._generate_fallback_response(query, analysis)

    async def generate_html_report(self, query: str, analysis: dict) -> str:
        """Generate an HTML report."""
        try:
            result = await self.html_chain.ainvoke({
                "query": query,
                "analysis_results": str(analysis.get("insights", [])),
                "health_scores": str(analysis.get("health_scores", [])),
                "kpi_summary": str(analysis.get("kpi_summary", {})),
            })
            return result.content
        except Exception as e:
            logger.warning("HTML LLM unavailable — returning styled fallback: %s", e)
            md = self._generate_fallback_response(query, analysis)
            return simple_html_report_shell(md)

    async def generate_streaming_response(self, query: str, analysis: dict, role: str = "manager"):
        """Generate a streaming response."""
        try:
            async for chunk in self.report_chain.astream({
                "query": query,
                "role": role,
                "analysis_results": str(analysis.get("insights", [])),
                "health_scores": str(analysis.get("health_scores", [])),
                "kpi_summary": str(analysis.get("kpi_summary", {})),
            }):
                if hasattr(chunk, "content") and chunk.content:
                    yield chunk.content
        except Exception as e:
            logger.warning("Streaming LLM unavailable — sending natural fallback: %s", e)
            text = self._generate_fallback_response(query, analysis)
            chunk_size = 280
            for i in range(0, len(text), chunk_size):
                yield text[i : i + chunk_size]

    def _generate_fallback_response(self, query: str, analysis: dict) -> str:
        """Warm, human copy when Groq is down, rate-limited, or misconfigured."""
        kpi = analysis.get("kpi_summary") or {}
        insights = analysis.get("insights", [])
        health_scores = analysis.get("health_scores", [])
        intro = None
        if analysis.get("fallback_mode"):
            intro = (
                "The insight model could not run just now, so I synthesized this straight from your "
                "CSV-backed metrics — it is still accurate for the portfolio snapshot."
            )
        return compose_natural_markdown(
            query,
            kpi,
            insights,
            health_scores,
            intro_note=intro,
        )
