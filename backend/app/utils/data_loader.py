"""Data loading utilities for CSV/JSON files."""

import csv
import json
import logging
from pathlib import Path
from typing import Optional

from app.core.config import settings
from app.core.exceptions import DataRetrievalError

logger = logging.getLogger("delivery_agent")


class DataLoader:
    """Loads and caches data from local CSV/JSON files."""

    def __init__(self, data_dir: Optional[str] = None):
        self.data_dir = Path(data_dir or settings.DATA_DIR)
        self._cache: dict = {}

    def load_csv(self, filename: str) -> list[dict]:
        """Load a CSV file and return as list of dicts."""
        cache_key = f"csv:{filename}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        filepath = self.data_dir / filename
        if not filepath.exists():
            raise DataRetrievalError(f"CSV file not found: {filepath}")

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                data = [row for row in reader]
            self._cache[cache_key] = data
            logger.info(f"Loaded {len(data)} rows from {filename}")
            return data
        except Exception as e:
            raise DataRetrievalError(f"Failed to load CSV {filename}: {e}")

    def load_json(self, filename: str) -> list[dict] | dict:
        """Load a JSON file."""
        cache_key = f"json:{filename}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        filepath = self.data_dir / filename
        if not filepath.exists():
            raise DataRetrievalError(f"JSON file not found: {filepath}")

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            self._cache[cache_key] = data
            logger.info(f"Loaded data from {filename}")
            return data
        except Exception as e:
            raise DataRetrievalError(f"Failed to load JSON {filename}: {e}")

    def get_all_projects(self) -> list[dict]:
        """Load all project data."""
        return self.load_csv("projects.csv")

    def get_all_sprints(self) -> list[dict]:
        """Load all sprint data."""
        return self.load_json("sprints.json")

    def get_all_timesheets(self) -> list[dict]:
        """Load all timesheet data."""
        return self.load_csv("timesheets.csv")

    def get_project_by_name(self, name: str) -> Optional[dict]:
        """Find a project by name (case-insensitive)."""
        projects = self.get_all_projects()
        for p in projects:
            if p.get("project_name", "").lower() == name.lower():
                return p
        return None

    def clear_cache(self):
        """Clear the data cache."""
        self._cache.clear()
        logger.info("Data cache cleared")
