"""Custom exception classes for the application."""


class AgentException(Exception):
    """Base exception for agent errors."""
    pass


class DataRetrievalError(AgentException):
    """Raised when data retrieval fails."""
    pass


class LLMError(AgentException):
    """Raised when LLM inference fails."""
    pass


class OrchestrationError(AgentException):
    """Raised when agent orchestration fails."""
    pass


class VectorStoreError(AgentException):
    """Raised when vector store operations fail."""
    pass
