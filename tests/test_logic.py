"""Unit-Tests für die TODO-Geschäftslogik."""

import pytest
from logic import TodoManager


class TestTodoManager:
    """Testfälle für TodoManager."""

    def setup_method(self):
        """Initialisiert einen neuen TodoManager vor jedem Test."""
        self.manager = TodoManager(":memory:")

    def test_create_todo(self):
        """Testet die Erstellung eines TODOs."""
        todo = self.manager.create_todo(
            title="Einkauf machen",
            description="Milk, Bread, Eggs",
            priority="high"
        )

        assert todo["title"] == "Einkauf machen"
        assert todo["description"] == "Milk, Bread, Eggs"
        assert todo["priority"] == "high"
        assert todo["status"] == "open"
        assert todo["id"] is not None
        assert todo["created_at"] is not None
        assert todo["updated_at"] is not None

    def test_create_todo_default_priority(self):
        """Testet die Standard-Priorität (medium)."""
        todo = self.manager.create_todo(title="Test")
        assert todo["priority"] == "medium"

    def test_create_todo_empty_title_raises_error(self):
        """Testet dass leerer Titel Fehler wirft."""
        with pytest.raises(ValueError, match="Titel darf nicht leer sein"):
            self.manager.create_todo(title="   ")

    def test_update_todo(self):
        """Testet die Aktualisierung eines TODOs."""
        todo = self.manager.create_todo(
            title="Original Titel",
            priority="low"
        )

        result = self.manager.update_todo(
            todo["id"],
            title="Neuer Titel",
            priority="high"
        )

        assert result is True
        todos = self.manager.get_todos()
        assert todos[0]["title"] == "Neuer Titel"
        assert todos[0]["priority"] == "high"

    def test_update_todo_invalid_priority(self):
        """Testet dass ungültige Priorität Fehler wirft."""
        todo = self.manager.create_todo(title="Test")
        
        with pytest.raises(ValueError, match="Priorität muss 'low', 'medium' oder 'high' sein"):
            self.manager.update_todo(todo["id"], priority="invalid")

    def test_delete_todo(self):
        """Testet das Löschen eines TODOs."""
        todo = self.manager.create_todo(title="Zu löschen")
        
        result = self.manager.delete_todo(todo["id"])

        assert result is True
        todos = self.manager.get_todos()
        assert len(todos) == 0

    def test_delete_todo_not_found(self):
        """Testet dass nicht existierender TODO Fehler wirft."""
        with pytest.raises(ValueError, match="TODO mit ID"):
            self.manager.delete_todo("non-existent-id")

    def test_toggle_status(self):
        """Testet das Umschalten des Status."""
        todo = self.manager.create_todo(title="Test", status="open")
        
        # Erster Toggle: open -> completed
        result1 = self.manager.toggle_status(todo["id"])
        assert result1 is True
        
        todos = self.manager.get_todos()
        assert todos[0]["status"] == "completed"

        # Zweiter Toggle: completed -> open
        result2 = self.manager.toggle_status(todo["id"])
        assert result2 is True
        
        todos = self.manager.get_todos()
        assert todos[0]["status"] == "open"

    def test_search_todos(self):
        """Testet die Suche nach TODOs."""
        self.manager.create_todo(title="Bericht schreiben", description="Wichtig")
        self.manager.create_todo(title="Einkauf", description="Milk, Bread")
        self.manager.create_todo(title="Meeting vorbereiten", description="Agenda erstellen")

        # Suche nach "Bericht"
        results = self.manager.search_todos("Bericht")
        assert len(results) == 1
        assert results[0]["title"] == "Bericht schreiben"

        # Suche nach "Milk" (in Beschreibung)
        results = self.manager.search_todos("Milk")
        assert len(results) == 1
        assert results[0]["description"] == "Milk, Bread"

    def test_filter_by_status(self):
        """Testet das Filtern nach Status."""
        self.manager.create_todo(title="Offen", status="open")
        self.manager.create_todo(title="Abgeschlossen", status="completed")

        open_todos = self.manager.filter_by_status("open")
        assert len(open_todos) == 1
        assert open_todos[0]["title"] == "Offen"

        completed_todos = self.manager.filter_by_status("completed")
        assert len(completed_todos) == 1
        assert completed_todos[0]["title"] == "Abgeschlossen"

    def test_filter_by_priority(self):
        """Testet das Filtern nach Priorität."""
        self.manager.create_todo(title="High", priority="high")
        self.manager.create_todo(title="Medium", priority="medium")
        self.manager.create_todo(title="Low", priority="low")

        high_todos = self.manager.filter_by_priority("high")
        assert len(high_todos) == 1
        assert high_todos[0]["title"] == "High"

    def test_persistence(self):
        """Testet dass Daten persistiert werden."""
        todos = [
            {"id": "1", "title": "Test 1"},
            {"id": "2", "title": "Test 2"}
        ]
        
        self.manager.save_todos(todos)
        loaded = self.manager.get_todos()

        assert len(loaded) == 2
        assert loaded[0]["title"] == "Test 1"
        assert loaded[1]["title"] == "Test 2"
