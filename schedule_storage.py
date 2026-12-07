"""ScheduleStorage persistence handler for JSON and CSV formats."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from .schedule import Schedule


class ScheduleStorage:
    """Saves and loads Schedule records to and from JSON or CSV files.

    Attributes:
        _file_path (Path): Target storage file path.
        _file_format (str): Storage format ('json' or 'csv').
    """

    SUPPORTED_FORMATS: set[str] = {"json", "csv"}
    CSV_FIELDS: list[str] = [
        "type",
        "schedule_id",
        "title",
        "description",
        "start_date",
        "end_date",
        "category",
        "status",
        "recurrence_type",
        "recurrence_interval",
        "recurrence_end_date",
    ]

    def __init__(self, file_path: str | Path, file_format: str | None = None) -> None:
        """Initialize ScheduleStorage with a file path and optional format inference."""
        path_obj = Path(file_path)
        if file_format is None:
            inferred = path_obj.suffix.lstrip(".").lower()
            fmt = inferred if inferred in self.SUPPORTED_FORMATS else "json"
        else:
            fmt = file_format.strip().lower()

        if fmt not in self.SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported file_format '{file_format}'. Use 'json' or 'csv'.")

        self._file_path: Path = path_obj
        self._file_format: str = fmt

    @property
    def file_path(self) -> Path:
        """Path: Configured storage path."""
        return self._file_path

    @property
    def file_format(self) -> str:
        """str: Configured storage format ('json' or 'csv')."""
        return self._file_format

    def save_data(self, schedules: list[Schedule]) -> None:
        """Serialize and write a list of schedules to disk."""
        self._file_path.parent.mkdir(parents=True, exist_ok=True)
        serialized = [sched.to_dict() for sched in schedules]

        if self._file_format == "json":
            with self._file_path.open("w", encoding="utf-8") as fh:
                json.dump(serialized, fh, indent=2)
        else:
            with self._file_path.open("w", encoding="utf-8", newline="") as fh:
                writer = csv.DictWriter(fh, fieldnames=self.CSV_FIELDS)
                writer.writeheader()
                for row in serialized:
                    normalized_row = {field: row.get(field, "") for field in self.CSV_FIELDS}
                    writer.writerow(normalized_row)

    def load_data(self) -> list[Schedule]:
        """Read and reconstruct schedules from the configured JSON or CSV file."""
        if not self._file_path.exists():
            raise FileNotFoundError(f"Schedule storage file not found: {self._file_path}")

        if self._file_format == "json":
            with self._file_path.open("r", encoding="utf-8") as fh:
                raw_items = json.load(fh)
            return [Schedule.from_dict(item) for item in raw_items]

        schedules: list[Schedule] = []
        with self._file_path.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                schedules.append(Schedule.from_dict(row))
        return schedules
