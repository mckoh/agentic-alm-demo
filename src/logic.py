"""Geschäftslogik für TODO-Verwaltung."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Dict, Optional
from uuid import uuid4


class TodoManager:
    """Verwaltet TODO-Daten in einer JSON-Datei."""

    def __init__(self, data_path: str = "data/todos.json"):
        self.data_path = Path(data_path)
        self._ensure_data_file()

    def _ensure_data_file(self):
        """Stellt sicher, dass die Daten-Datei existiert."""
        if not self.data_path.exists():
            self.data_path.parent.mkdir(parents=True, exist_ok=True)
            self.save_todos([])

    def _load_todos(self) -> List[Dict]:
        """Lädt TODOs aus der JSON-Datei."""
        try:
            with open(self.data_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data.get("todos", [])
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _save_todos(self, todos: List[Dict]):
        """Speichert TODOs in der JSON-Datei."""
        data = {"version": "1.0", "schema_date": "2024-12-11", "todos": todos}
        with open(self.data_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def get_todos(self) -> List[Dict]:
        """Lädt alle TODOs."""
        return self._load_todos()

    def save_todos(self, todos: List[Dict]):
        """Speichert alle TODOs."""
        self._save_todos(todos)

    def create_todo(
        self,
        title: str,
        description: Optional[str] = None,
        priority: str = "medium",
        status: str = "open"
    ) -> Dict:
        """Erstellt einen neuen TODO."""
        if not title.strip():
            raise ValueError("Titel darf nicht leer sein")

        priority_lower = priority.lower()
        if priority_lower not in ["low", "medium", "high"]:
            raise ValueError("Priorität muss 'low', 'medium' oder 'high' sein")

        status_lower = status.lower()
        if status_lower not in ["open", "completed"]:
            raise ValueError("Status muss 'open' oder 'completed' sein")

        now = datetime.now(timezone.utc).isoformat() + "Z"
        todo = {
            "id": str(uuid4()),
            "title": title.strip(),
            "description": description.strip() if description else None,
            "priority": priority_lower,
            "status": status_lower,
            "created_at": now,
            "updated_at": now
        }

        todos = self._load_todos()
        todos.append(todo)
        self.save_todos(todos)
        return todo

    def update_todo(self, todo_id: str, **kwargs) -> bool:
        """Aktualisiert einen TODO."""
        todos = self._load_todos()
        
        for i, todo in enumerate(todos):
            if todo["id"] == todo_id:
                # Titel ist immer erforderlich
                if "title" in kwargs and not kwargs["title"].strip():
                    raise ValueError("Titel darf nicht leer sein")
                
                # Beschreibung optional
                if "description" in kwargs:
                    todos[i]["description"] = (
                        kwargs["description"].strip() 
                        if kwargs["description"] else None
                    )
                
                # Priorität validieren und aktualisieren
                if "priority" in kwargs:
                    priority_lower = kwargs["priority"].lower()
                    if priority_lower not in ["low", "medium", "high"]:
                        raise ValueError("Priorität muss 'low', 'medium' oder 'high' sein")
                    todos[i]["priority"] = priority_lower
                
                # Status validieren und aktualisieren
                if "status" in kwargs:
                    status = kwargs["status"].lower()
                    if status not in ["open", "completed"]:
                        raise ValueError("Status muss 'open' oder 'completed' sein")
                    todos[i]["status"] = status
                
                # Titel aktualisieren (wenn vorhanden)
                if "title" in kwargs:
                    todos[i]["title"] = kwargs["title"].strip()
                
                # Timestamp aktualisieren
                todos[i]["updated_at"] = datetime.now(timezone.utc).isoformat() + "Z"
                
                self.save_todos(todos)
                return True
        
        raise ValueError(f"TODO mit ID '{todo_id}' nicht gefunden")

    def delete_todo(self, todo_id: str) -> bool:
        """Löscht einen TODO."""
        todos = self._load_todos()
        
        for i, todo in enumerate(todos):
            if todo["id"] == todo_id:
                todos.pop(i)
                self.save_todos(todos)
                return True
        
        raise ValueError(f"TODO mit ID '{todo_id}' nicht gefunden")

    def toggle_status(self, todo_id: str) -> bool:
        """Schaltet den Status eines TODOs um."""
        todos = self._load_todos()
        
        for i, todo in enumerate(todos):
            if todo["id"] == todo_id:
                current_status = todo["status"]
                new_status = "completed" if current_status == "open" else "open"
                todos[i]["status"] = new_status
                todos[i]["updated_at"] = datetime.now(timezone.utc).isoformat() + "Z"
                
                self.save_todos(todos)
                return True
        
        raise ValueError(f"TODO mit ID '{todo_id}' nicht gefunden")

    def search_todos(self, query: str) -> List[Dict]:
        """Sucht TODOs nach Titel oder Beschreibung."""
        todos = self._load_todos()
        query_lower = query.lower()
        
        return [
            todo for todo in todos
            if query_lower in todo["title"].lower()
            or (todo.get("description") and query_lower in todo["description"].lower())
        ]

    def filter_by_status(self, status: str) -> List[Dict]:
        """Filtert TODOs nach Status."""
        status_lower = status.lower()
        if status_lower not in ["open", "completed"]:
            raise ValueError("Status muss 'open' oder 'completed' sein")
        
        todos = self._load_todos()
        return [todo for todo in todos if todo["status"] == status_lower]

    def filter_by_priority(self, priority: str) -> List[Dict]:
        """Filtert TODOs nach Priorität."""
        todos = self._load_todos()
        return [todo for todo in todos if todo["priority"] == priority.lower()]
