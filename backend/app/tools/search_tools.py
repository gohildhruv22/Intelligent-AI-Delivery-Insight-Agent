"""Semantic search tool for vector-based retrieval."""

from langchain_core.tools import tool


class SemanticSearchTool:
    """Wrapper for semantic search functionality."""

    def __init__(self, data_retrieval_agent):
        self.agent = data_retrieval_agent

    def as_tool(self):
        agent = self.agent

        @tool
        async def semantic_search(query: str) -> str:
            """Search project data using semantic similarity. Use for complex or contextual queries."""
            results = await agent.semantic_search(query, k=5)
            if not results:
                return "No relevant results found."
            return "\n\n---\n\n".join(r["content"] for r in results)

        return semantic_search
