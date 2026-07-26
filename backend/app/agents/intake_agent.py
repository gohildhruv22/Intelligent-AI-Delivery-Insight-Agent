"""Intake Agent: Handles user interaction and query parsing."""

import logging
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from app.core.config import settings
from app.utils.natural_fallback import keyword_intent_hint

logger = logging.getLogger("delivery_agent")

INTENT_PARSE_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an intent parsing agent for a delivery management insight system.
Analyze the user's query and extract structured intent information.

You MUST respond with valid JSON only, with these fields:
- "intent": one of ["project_health", "risk_analysis", "report_generation", "project_detail", "team_analysis", "sprint_analysis", "general_query", "comparison"]
- "entities": dict with extracted entities like project names, team members, date ranges
- "filters": dict with any filters like status, priority, risk_level
- "output_format": one of ["summary", "detailed", "report", "comparison", "dashboard"]
- "confidence": float 0-1 indicating confidence in intent classification

Examples:
User: "What is the health of our projects?"
{{"intent": "project_health", "entities": {{"scope": "all"}}, "filters": {{}}, "output_format": "dashboard", "confidence": 0.95}}

User: "Which projects are at risk?"
{{"intent": "risk_analysis", "entities": {{"scope": "all"}}, "filters": {{"risk_level": "high"}}, "output_format": "summary", "confidence": 0.95}}

User: "Give me a report on Phoenix Platform Migration"
{{"intent": "project_detail", "entities": {{"project_name": "Phoenix Platform Migration"}}, "filters": {{}}, "output_format": "detailed", "confidence": 0.90}}
"""),
    ("human", "{query}")
])


class IntakeAgent:
    """Parses user queries and extracts structured intent."""

    def __init__(self):
        self.llm = ChatGroq(
            api_key=settings.GROQ_API_KEY,
            model_name=settings.GROQ_MODEL,
            temperature=0.0,
            max_tokens=1024,
        )
        self.parser = JsonOutputParser()
        self.chain = INTENT_PARSE_PROMPT | self.llm | self.parser
        logger.info("IntakeAgent initialized")

    async def parse_query(self, query: str, role: str = "manager") -> dict:
        """Parse a user query into structured intent."""
        try:
            logger.info(f"Parsing query: {query[:100]}...")
            result = await self.chain.ainvoke({"query": query})

            # Add role context
            result["user_role"] = role
            result["original_query"] = query

            logger.info(f"Parsed intent: {result.get('intent')} (confidence: {result.get('confidence')})")
            return result

        except Exception as e:
            logger.warning("Intent LLM failed (%s); using keyword routing if possible", e)
            hinted = keyword_intent_hint(query)
            if hinted:
                hinted["user_role"] = role
                hinted["original_query"] = query
                logger.info("Intent from keyword fallback: %s", hinted.get("intent"))
                return hinted
            return {
                "intent": "general_query",
                "entities": {"scope": "all"},
                "filters": {},
                "output_format": "summary",
                "confidence": 0.45,
                "user_role": role,
                "original_query": query,
            }
