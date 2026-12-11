"""Geschäftslogik für TODO-Verwaltung."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Dict, Optional, Any
from uuid import uuid4


class TodoManager:
    """Verwaltet TODO-Daten in einer JSON-Datei."""

    def __init__(self, data_path: str = "data/todos.json"):
        self.data_path = Path(data_path)
        self._ensure_data_file()

    def get_all_users(self) -> List[Dict]:
        """Lädt alle Benutzer."""
        return self._load_users()

    def _load_users(self) -> List[Dict]:
        """Lädt Benutzer aus der JSON-Datei."""
        try:
            with open(self.data_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return list(data.get("users", []))  # type: ignore[list-item]
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _save_users(self, users: List[Dict]) -> None:
        """Speichert Benutzer in der JSON-Datei."""
        todos = self._load_todos()
        data = {
            "version": "2.0",
            "schema_date": "2025-12-11",
            "todos": todos,
            "users": users,
        }
        with open(self.data_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def _ensure_data_file(self) -> None:
        """Stellt sicher, dass die Daten-Datei existiert."""
        if not self.data_path.exists():
            self.data_path.parent.mkdir(parents=True, exist_ok=True)
            todos: list[dict[Any, Any]] = []
            users: list[dict[str, str]] = []
            data = {
                "version": "2.0",
                "schema_date": "2025-12-11",
                "todos": todos,
                "users": users,
            }
            with open(self.data_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

    def _load_todos(self) -> List[Dict]:
        """Lädt TODOs aus der JSON-Datei."""
        try:
            with open(self.data_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return list(data.get("todos", []))  # type: ignore[list-item]
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _save_todos(self, todos: List[Dict]) -> None:
        """Speichert TODOs in der JSON-Datei."""
        users = self._load_users()
        data = {
            "version": "2.0",
            "schema_date": "2025-12-11",
            "todos": todos,
            "users": users,
        }
        with open(self.data_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def get_todos(self) -> List[Dict]:
        """Lädt alle TODOs."""
        return self._load_todos()

    def save_todos(self, todos: List[Dict]) -> None:
        """Speichert alle TODOs."""
        self._save_todos(todos)

    def create_todo(
        self,
        title: str,
        description: Optional[str] = None,
        priority: str = "medium",
        status: str = "open",
        assigned_to_id: Optional[str] = None,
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
            "assigned_to_id": assigned_to_id,
            "assigned_to_name": None,
            "created_at": now,
            "updated_at": now,
        }

        # Validierung: Wenn assigned_to_id angegeben, muss der Benutzer existieren
        if assigned_to_id is not None:
            users = self._load_users()

            # Prüfen ob User existiert ODER bereits durch TODO referenziert wird
            existing_user_ids = set(u["id"] for u in users)
            referenced_user_ids = set(
                t.get("assigned_to_id")
                for t in self._load_todos()
                if t.get("assigned_to_id")
            )

            if (
                assigned_to_id not in existing_user_ids
                and assigned_to_id not in referenced_user_ids
            ):
                raise ValueError(f"Benutzer mit ID '{assigned_to_id}' nicht gefunden")

        # Wenn assigned_to_id angegeben, Name setzen
        if assigned_to_id is not None:
            users = self._load_users()
            for user in users:
                if user["id"] == assigned_to_id:
                    todo["assigned_to_name"] = user["name"]
                    break

        todos = self._load_todos()
        todos.append(todo)
        self.save_todos(todos)
        return todo

    def update_todo(self, todo_id: str, **kwargs: Any) -> bool:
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
                        kwargs["description"].strip() if kwargs["description"] else None
                    )

                # Priorität validieren und aktualisieren
                if "priority" in kwargs:
                    priority_lower = kwargs["priority"].lower()
                    if priority_lower not in ["low", "medium", "high"]:
                        raise ValueError(
                            "Priorität muss 'low', 'medium' oder 'high' sein"
                        )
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

                # Assigned to aktualisieren (wenn vorhanden)
                if "assigned_to_id" in kwargs:
                    assigned_to_id = kwargs["assigned_to_id"]
                    if assigned_to_id is not None:
                        users = self._load_users()

                        # Prüfen ob User existiert ODER bereits durch TODO referenziert wird
                        existing_user_ids = set(u["id"] for u in users)
                        referenced_user_ids = set(
                            t.get("assigned_to_id")
                            for t in todos
                            if t.get("assigned_to_id")
                        )

                        if (
                            assigned_to_id not in existing_user_ids
                            and assigned_to_id not in referenced_user_ids
                        ):
                            raise ValueError(
                                f"Benutzer mit ID '{assigned_to_id}' nicht gefunden"
                            )
                        else:
                            todos[i]["assigned_to_id"] = assigned_to_id
                            for user in users:
                                if user["id"] == assigned_to_id:
                                    todos[i]["assigned_to_name"] = user["name"]
                                    break
                    else:
                        todos[i]["assigned_to_id"] = None
                        todos[i]["assigned_to_name"] = None

                self.save_todos(todos)
                return True

        raise ValueError(f"TODO mit ID '{todo_id}' nicht gefunden")

    def add_user(self, name: str) -> Dict:
        """Fügt einen neuen Benutzer hinzu."""
        if not name.strip():
            raise ValueError("Name darf nicht leer sein")

        users = self._load_users()

        # Prüfen ob Name bereits existiert
        for user in users:
            if user["name"].strip().lower() == name.strip().lower():
                raise ValueError(f"Benutzer '{name}' existiert bereits")

        new_user = {"id": str(uuid4()), "name": name.strip()}

        users.append(new_user)
        self._save_users(users)
        return new_user

    def get_user(self, user_id: str) -> Optional[Dict]:
        """Sucht einen Benutzer nach ID."""
        users = self._load_users()
        for user in users:
            if user["id"] == user_id:
                return user
        return None

    def delete_todo(self, todo_id: str) -> bool:
        """Löscht einen TODO."""
        todos = self._load_todos()

        for i, todo in enumerate(todos):
            if todo["id"] == todo_id:
                todos.pop(i)

                # Wenn der TODO zugewiesen war, prüfen ob noch andere TODOs diesen Benutzer nutzen
                assigned_to_id = todo.get("assigned_to_id")
                if assigned_to_id is not None:
                    # Zählen wie viele TODOs diesen Benutzer noch nutzen
                    remaining_count = sum(
                        1 for t in todos if t.get("assigned_to_id") == assigned_to_id
                    )
                    if remaining_count == 0:
                        # Kein anderer TODO nutzt diesen Benutzer mehr, löschen
                        users = self._load_users()
                        users = [u for u in users if u["id"] != assigned_to_id]
                        self._save_users(users)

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
            todo
            for todo in todos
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

    def filter_by_assignee(self, user_id: Optional[str]) -> List[Dict]:
        """Filtert TODOs nach zugewiesener Person."""
        todos = self._load_todos()
        if user_id is None:
            return [todo for todo in todos if todo.get("assigned_to_id") is None]
        return [todo for todo in todos if todo.get("assigned_to_id") == user_id]
