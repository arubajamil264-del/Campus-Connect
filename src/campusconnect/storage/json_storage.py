"""Reusable JSON storage utilities with context management and atomic file writes."""

import json
import os
import tempfile
from contextlib import contextmanager
from json import JSONDecodeError
from pathlib import Path
from typing import Any, Iterator


@contextmanager
def open_json_file(
    file_path: str | Path,
    mode: str = "r",
    encoding: str = "utf-8",
) -> Iterator[Any]:
    """Custom context manager for safely opening and closing JSON files."""
    file_obj = open(file_path, mode, encoding=encoding)
    try:
        yield file_obj
    finally:
        file_obj.close()


class JSONStorage:
    """Manages persistent JSON storage with safe initialization and atomic writes."""

    def __init__(self, file_path: str | Path) -> None:
        self.file_path = Path(file_path)

    def initialize_file(self, default_data: Any = None) -> None:
        """Create the JSON file with default data only if it does not already exist."""
        if self.file_path.exists():
            return
        initial = [] if default_data is None else default_data
        self._atomic_write(initial)

    def _atomic_write(self, payload: Any) -> None:
        """Write JSON safely via a temporary file and atomic rename."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        temp_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.file_path.parent,
                prefix=f".{self.file_path.stem}_",
                suffix=".tmp",
                delete=False,
            ) as tmp_file:
                temp_path = Path(tmp_file.name)

            with open_json_file(temp_path, "w") as f:
                json.dump(payload, f, indent=4, ensure_ascii=False)

            os.replace(temp_path, self.file_path)
        except PermissionError:
            if temp_path and temp_path.exists():
                temp_path.unlink(missing_ok=True)
            raise
        except OSError:
            if temp_path and temp_path.exists():
                temp_path.unlink(missing_ok=True)
            raise

    def load_data(self) -> list[dict[str, Any]]:
        """Load a list of JSON records, returning an empty list on missing or invalid data."""
        if not self.file_path.exists():
            return []

        try:
            with open_json_file(self.file_path, "r") as f:
                content = f.read().strip()
                if not content:
                    return []
                data = json.loads(content)
                if not isinstance(data, list):
                    return []
                return data
        except (FileNotFoundError, JSONDecodeError, PermissionError):
            return []

    def save_data(self, data: list[dict[str, Any]]) -> None:
        """Persist a list of records atomically to JSON."""
        self._atomic_write(data)

    def load_object(self, default: dict[str, Any] | None = None) -> dict[str, Any]:
        """Load a single JSON object (e.g., student profile), returning default on error."""
        fallback = dict(default) if default is not None else {}
        if not self.file_path.exists():
            return fallback

        try:
            with open_json_file(self.file_path, "r") as f:
                content = f.read().strip()
                if not content:
                    return fallback
                data = json.loads(content)
                if not isinstance(data, dict):
                    return fallback
                return data
        except (FileNotFoundError, JSONDecodeError, PermissionError):
            return fallback

    def save_object(self, data: dict[str, Any]) -> None:
        """Persist a single JSON object atomically."""
        self._atomic_write(data)

    def add_record(self, record: dict[str, Any], id_key: str = "id") -> bool:
        """Append a record while preventing duplicate IDs when id_key is present.

        Returns True if the record was added, False if a duplicate ID already exists.
        """
        data = self.load_data()
        if id_key in record:
            record_id = record[id_key]
            if any(item.get(id_key) == record_id for item in data):
                return False
        data.append(record)
        self.save_data(data)
        return True

    def update_record(
        self,
        record_id: Any,
        updated_fields: dict[str, Any],
        id_key: str = "id",
    ) -> bool:
        """Update an existing record matching record_id. Returns True if updated."""
        data = self.load_data()
        updated = False
        for index, item in enumerate(data):
            if item.get(id_key) == record_id:
                new_item = dict(item)
                new_item.update(updated_fields)
                new_item[id_key] = record_id
                data[index] = new_item
                updated = True
                break
        if updated:
            self.save_data(data)
        return updated

    def delete_record(self, record_id: Any, id_key: str = "id") -> bool:
        """Delete a record matching record_id. Returns True if a record was removed."""
        data = self.load_data()
        filtered = [item for item in data if item.get(id_key) != record_id]
        if len(filtered) == len(data):
            return False
        self.save_data(filtered)
        return True


def read_json(file_path: str | Path) -> list[dict[str, Any]]:
    """Convenience function to read a JSON list from file_path."""
    return JSONStorage(file_path).load_data()


def write_json(file_path: str | Path, data: list[dict[str, Any]]) -> None:
    """Convenience function to atomically write a JSON list to file_path."""
    JSONStorage(file_path).save_data(data)


def add_json_record(file_path: str | Path, record: dict[str, Any], id_key: str = "id") -> bool:
    """Convenience function to add a record to a JSON list file."""
    return JSONStorage(file_path).add_record(record, id_key=id_key)


def update_json_record(
    file_path: str | Path,
    record_id: Any,
    updated_fields: dict[str, Any],
    id_key: str = "id",
) -> bool:
    """Convenience function to update a record in a JSON list file."""
    return JSONStorage(file_path).update_record(record_id, updated_fields, id_key=id_key)


def delete_json_record(file_path: str | Path, record_id: Any, id_key: str = "id") -> bool:
    """Convenience function to delete a record from a JSON list file."""
    return JSONStorage(file_path).delete_record(record_id, id_key=id_key)
