"""Data Retrieval Agent: Handles data fetching from local sources and vector search."""

import logging
from typing import Optional
from pathlib import Path

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from app.core.config import settings
from app.core.exceptions import DataRetrievalError
from app.utils.data_loader import DataLoader

logger = logging.getLogger("delivery_agent")


class DataRetrievalAgent:
    """Retrieves data from local files and vector store."""

    def __init__(self):
        self.data_loader = DataLoader()
        self.embeddings = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
        )
        self.vector_store: Optional[Chroma] = None
        self._initialize_vector_store()
        logger.info("DataRetrievalAgent initialized")

    def _initialize_vector_store(self):
        """Build vector store from project data."""
        try:
            documents = self._create_documents()
            if not documents:
                logger.warning("No documents to index")
                return

            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=500,
                chunk_overlap=50,
            )
            splits = text_splitter.split_documents(documents)

            persist_dir = settings.CHROMA_PERSIST_DIR
            Path(persist_dir).mkdir(parents=True, exist_ok=True)

            self.vector_store = Chroma.from_documents(
                documents=splits,
                embedding=self.embeddings,
                persist_directory=persist_dir,
                collection_name="delivery_data",
            )
            logger.info(f"Vector store initialized with {len(splits)} chunks")
        except Exception as e:
            logger.error(f"Vector store initialization failed: {e}")

    def _create_documents(self) -> list[Document]:
        """Convert project data into LangChain documents."""
        documents = []

        # Projects
        try:
            projects = self.data_loader.get_all_projects()
            for p in projects:
                content = (
                    f"Project: {p['project_name']}\n"
                    f"Client: {p['client']}\n"
                    f"Status: {p['status']}\n"
                    f"Priority: {p['priority']}\n"
                    f"Category: {p['category']}\n"
                    f"Budget: ${p['budget']} | Spent: ${p['spent']}\n"
                    f"Completion: {p['completion_pct']}%\n"
                    f"Team Size: {p['team_size']}\n"
                    f"Schedule Variance: {p['schedule_variance']} days\n"
                    f"Budget Variance: {p['budget_variance']}%\n"
                    f"Defect Rate: {p['defect_rate']}\n"
                    f"Team Utilization: {p['team_utilization']}%\n"
                    f"Sprint Velocity: {p['sprint_velocity']}\n"
                    f"Risk Level: {p['risk_level']}\n"
                    f"Project Manager: {p['project_manager']}\n"
                    f"Timeline: {p['start_date']} to {p['end_date']}"
                )
                documents.append(Document(
                    page_content=content,
                    metadata={"source": "projects", "project_id": p["project_id"], "project_name": p["project_name"]},
                ))
        except Exception as e:
            logger.error(f"Failed to load projects: {e}")

        # Sprints
        try:
            sprints = self.data_loader.get_all_sprints()
            for s in sprints:
                blockers_str = ", ".join(s.get("blockers", [])) or "None"
                goals_str = ", ".join(s.get("goals", [])) or "None"
                content = (
                    f"Sprint: {s['sprint_name']}\n"
                    f"Project: {s['project_id']}\n"
                    f"Status: {s['status']}\n"
                    f"Planned Points: {s['planned_points']}\n"
                    f"Completed Points: {s['completed_points']}\n"
                    f"Carried Over: {s['carried_over']}\n"
                    f"Blockers: {blockers_str}\n"
                    f"Goals: {goals_str}\n"
                    f"Sprint Period: {s['start_date']} to {s['end_date']}"
                )
                documents.append(Document(
                    page_content=content,
                    metadata={"source": "sprints", "sprint_id": s["sprint_id"], "project_id": s["project_id"]},
                ))
        except Exception as e:
            logger.error(f"Failed to load sprints: {e}")

        # Timesheets aggregated by project
        try:
            timesheets = self.data_loader.get_all_timesheets()
            project_hours = {}
            for t in timesheets:
                pid = t["project_id"]
                if pid not in project_hours:
                    project_hours[pid] = {
                        "total_planned": 0, "total_actual": 0,
                        "total_overtime": 0, "employees": [],
                        "total_tasks_completed": 0, "total_tasks_assigned": 0,
                    }
                project_hours[pid]["total_planned"] += float(t["hours_planned"])
                project_hours[pid]["total_actual"] += float(t["hours_actual"])
                project_hours[pid]["total_overtime"] += float(t["overtime_hours"])
                project_hours[pid]["total_tasks_completed"] += int(t["tasks_completed"])
                project_hours[pid]["total_tasks_assigned"] += int(t["tasks_assigned"])
                project_hours[pid]["employees"].append(t["employee_name"])

            for pid, data in project_hours.items():
                content = (
                    f"Timesheet Summary for Project {pid}\n"
                    f"Total Planned Hours: {data['total_planned']}\n"
                    f"Total Actual Hours: {data['total_actual']}\n"
                    f"Total Overtime: {data['total_overtime']} hours\n"
                    f"Tasks Completed: {data['total_tasks_completed']}/{data['total_tasks_assigned']}\n"
                    f"Team Members: {', '.join(data['employees'])}"
                )
                documents.append(Document(
                    page_content=content,
                    metadata={"source": "timesheets", "project_id": pid},
                ))
        except Exception as e:
            logger.error(f"Failed to load timesheets: {e}")

        return documents

    async def retrieve_data(self, parsed_intent: dict) -> dict:
        """Retrieve relevant data based on parsed intent."""
        intent = parsed_intent.get("intent", "general_query")
        entities = parsed_intent.get("entities", {})
        filters = parsed_intent.get("filters", {})

        result = {
            "projects": [],
            "sprints": [],
            "timesheets": [],
            "vector_results": [],
            "query_context": "",
        }

        try:
            # Always load base project data
            result["projects"] = self.data_loader.get_all_projects()
            result["sprints"] = self.data_loader.get_all_sprints()
            result["timesheets"] = self.data_loader.get_all_timesheets()

            # Apply filters
            if filters.get("risk_level"):
                result["projects"] = [
                    p for p in result["projects"]
                    if p.get("risk_level", "").lower() == filters["risk_level"].lower()
                ]

            if entities.get("project_name"):
                name = entities["project_name"].lower()
                result["projects"] = [
                    p for p in result["projects"]
                    if name in p.get("project_name", "").lower()
                ]

            # Vector search for semantic context
            if self.vector_store:
                query = parsed_intent.get("original_query", "")
                docs = self.vector_store.similarity_search(query, k=5)
                result["vector_results"] = [
                    {"content": doc.page_content, "metadata": doc.metadata}
                    for doc in docs
                ]
                result["query_context"] = "\n\n".join([doc.page_content for doc in docs])

            logger.info(f"Retrieved {len(result['projects'])} projects, {len(result['sprints'])} sprints")
            return result

        except Exception as e:
            logger.error(f"Data retrieval failed: {e}")
            raise DataRetrievalError(f"Failed to retrieve data: {e}")

    async def semantic_search(self, query: str, k: int = 5) -> list[dict]:
        """Perform semantic search on indexed data."""
        if not self.vector_store:
            return []

        docs = self.vector_store.similarity_search(query, k=k)
        return [{"content": doc.page_content, "metadata": doc.metadata} for doc in docs]
