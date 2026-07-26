"""LangChain chains for multi-step processing."""

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from app.core.config import settings


def create_analysis_chain():
    """Create a chain for data analysis."""
    llm = ChatGroq(
        api_key=settings.GROQ_API_KEY,
        model_name=settings.GROQ_MODEL,
        temperature=0.1,
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert data analyst. Analyze the given data and provide insights."),
        ("human", "{input}"),
    ])

    return prompt | llm | StrOutputParser()


def create_summary_chain():
    """Create a chain for summarization."""
    llm = ChatGroq(
        api_key=settings.GROQ_API_KEY,
        model_name=settings.GROQ_MODEL,
        temperature=0.2,
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", "Summarize the following analysis into concise bullet points. Be specific with data."),
        ("human", "{input}"),
    ])

    return prompt | llm | StrOutputParser()
