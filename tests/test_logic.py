"""Unit-Tests für die TODO-Geschäftslogik."""

import pytest
import sys
import tempfile
from pathlib import Path

# Pfad zum src-Verzeichnis hinzufügen, damit imports funktionieren
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from logic import TodoManager


class TestTodoManager:
    """Testfälle für TodoManager."""

    def setup_method(self):
        """Initialisiert einen neuen TodoManager vor jedem Test."""
        # Temporäre Datei im Verzeichnis des Tests
        self.temp_dir = tempfile.mkdtemp()
        self.data_path = Path(self.temp_dir) / "todos.json"
        self.manager = TodoManager(str(self.data_path))

    def teardown_method(self):
        """Säubert nach jedem Test."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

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
        # Finden wir den aktualisierten TODO (nicht unbedingt Index 0)
        updated_todo = next(t for t in todos if t["id"] == todo["id"])
        assert updated_todo["title"] == "Neuer Titel"
        assert updated_todo["priority"] == "high"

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
        # Der gelöschte TODO sollte nicht mehr existieren
        assert not any(t["id"] == todo["id"] for t in todos)

    def test_delete_todo_not_found(self):
        """Testet dass nicht existierender TODO Fehler wirft."""
        with pytest.raises(ValueError, match="TODO mit ID"):
            self.manager.delete_todo("non-existent-id")

    def test_toggle_status(self):
        """Testet das Umschalten des Status."""
        todo = self.manager.create_todo(title="Test", priority="medium")
        
        # Erster Toggle: open -> completed
        result1 = self.manager.toggle_status(todo["id"])
        assert result1 is True
        
        todos = self.manager.get_todos()
        updated_todo = next(t for t in todos if t["id"] == todo["id"])
        assert updated_todo["status"] == "completed"

        # Zweiter Toggle: completed -> open
        result2 = self.manager.toggle_status(todo["id"])
        assert result2 is True
        
        todos = self.manager.get_todos()
        updated_todo = next(t for t in todos if t["id"] == todo["id"])
        assert updated_todo["status"] == "open"

    def test_search_todos(self):
        """Testet die Suche nach TODOs."""
        # Neue Instanz für sauberen Test
        manager = TodoManager(tempfile.mktemp())
        
        manager.create_todo(title="Bericht schreiben", description="Wichtig")
        manager.create_todo(title="Einkauf", description="Milk, Bread")
        manager.create_todo(title="Meeting vorbereiten", description="Agenda erstellen")

        # Suche nach "Bericht"
        results = manager.search_todos("Bericht")
        assert len(results) == 1
        assert results[0]["title"] == "Bericht schreiben"

        # Suche nach "Milk" (in Beschreibung)
        results = manager.search_todos("Milk")
        assert len(results) == 1
        assert results[0]["description"] == "Milk, Bread"

    def test_filter_by_status(self):
        """Testet das Filtern nach Status."""
        # Neue Instanz für sauberen Test
        manager = TodoManager(tempfile.mktemp())
        
        open_todo = manager.create_todo(title="Aufgabe offen", priority="medium")
        completed_todo = manager.create_todo(title="Aufgabe abgeschlossen", priority="medium", status="completed")

        open_todos = manager.filter_by_status("open")
        assert len(open_todos) == 1
        assert open_todos[0]["title"] == "Aufgabe offen"

        completed_todos = manager.filter_by_status("completed")
        assert len(completed_todos) == 1
        assert completed_todos[0]["title"] == "Aufgabe abgeschlossen"

    def test_filter_by_priority(self):
        """Testet das Filtern nach Priorität."""
        # Neue Instanz für sauberen Test
        manager = TodoManager(tempfile.mktemp())
        
        manager.create_todo(title="High", priority="high")
        manager.create_todo(title="Medium", priority="medium")
        manager.create_todo(title="Low", priority="low")

        high_todos = manager.filter_by_priority("high")
        assert len(high_todos) == 1
        assert high_todos[0]["title"] == "High"

    def test_add_user(self):
        """Testet das Hinzufügen eines Benutzers."""
        manager = TodoManager(tempfile.mktemp())
        
        user = manager.add_user("Max Mustermann")
        
        assert user["id"] is not None
        assert user["name"] == "Max Mustermann"
        
        # Zweites Mal sollte Fehler werfen
        with pytest.raises(ValueError, match="existiert bereits"):
            manager.add_user("Max Mustermann")

    def test_get_user(self):
        """Testet das Finden eines Benutzers nach ID."""
        manager = TodoManager(tempfile.mktemp())
        
        user1 = manager.add_user("Anna Schmidt")
        user2 = manager.add_user("Max Mustermann")
        
        # Benutzer finden
        found_user1 = manager.get_user(user1["id"])
        assert found_user1 is not None
        assert found_user1["name"] == "Anna Schmidt"
        
        # Nicht existierender Benutzer
        found_user3 = manager.get_user("non-existent-id")
        assert found_user3 is None

    def test_create_todo_with_assignment(self):
        """Testet TODO-Erstellung mit Zuweisung."""
        manager = TodoManager(tempfile.mktemp())
        
        # Zuerst Benutzer hinzufügen
        user = manager.add_user("Max Mustermann")
        
        todo = manager.create_todo(
            title="Aufgabe für Max",
            description="Wichtige Aufgabe",
            priority="high",
            assigned_to_id=user["id"]
        )
        
        assert todo["title"] == "Aufgabe für Max"
        assert todo["assigned_to_id"] == user["id"]
        assert todo["assigned_to_name"] == "Max Mustermann"

    def test_create_todo_without_assignment(self):
        """Testet TODO-Erstellung ohne Zuweisung."""
        manager = TodoManager(tempfile.mktemp())
        
        todo = manager.create_todo(
            title="Unzuweisbare Aufgabe",
            description="Keine Person zugewiesen"
        )
        
        assert todo["assigned_to_id"] is None
        assert todo["assigned_to_name"] is None

    def test_create_todo_invalid_assigned_to(self):
        """Testet dass ungültige Zuweisung Fehler wirft."""
        manager = TodoManager(tempfile.mktemp())
        
        with pytest.raises(ValueError, match="nicht gefunden"):
            manager.create_todo(
                title="Test",
                assigned_to_id="non-existent-id"
            )

    def test_update_todo_assignment(self):
        """Testet TODO-Zuweisung ändern."""
        manager = TodoManager(tempfile.mktemp())
        
        # Benutzer hinzufügen
        user1 = manager.add_user("Anna Schmidt")
        user2 = manager.add_user("Max Mustermann")
        
        todo = manager.create_todo(
            title="Aufgabe",
            assigned_to_id=user1["id"]
        )
        
        assert todo["assigned_to_name"] == "Anna Schmidt"
        
        # Zuweisung ändern
        result = manager.update_todo(todo["id"], assigned_to_id=user2["id"])
        assert result is True
        
        updated_todo = next(t for t in manager.get_todos() if t["id"] == todo["id"])
        assert updated_todo["assigned_to_name"] == "Max Mustermann"

    def test_update_todo_remove_assignment(self):
        """Testet TODO-Zuweisung entfernen."""
        manager = TodoManager(tempfile.mktemp())
        
        user = manager.add_user("Max Mustermann")
        todo = manager.create_todo(
            title="Aufgabe",
            assigned_to_id=user["id"]
        )
        
        assert todo["assigned_to_name"] == "Max Mustermann"
        
        # Zuweisung entfernen
        result = manager.update_todo(todo["id"], assigned_to_id=None)
        assert result is True
        
        updated_todo = next(t for t in manager.get_todos() if t["id"] == todo["id"])
        assert updated_todo["assigned_to_id"] is None
        assert updated_todo["assigned_to_name"] is None

    def test_filter_by_assignee(self):
        """Testet das Filtern nach zugewiesener Person."""
        manager = TodoManager(tempfile.mktemp())
        
        user1 = manager.add_user("Anna Schmidt")
        user2 = manager.add_user("Max Mustermann")
        
        # TODOs erstellen
        todo1 = manager.create_todo(title="Aufgabe 1", assigned_to_id=user1["id"])
        todo2 = manager.create_todo(title="Aufgabe 2", assigned_to_id=user1["id"])
        todo3 = manager.create_todo(title="Aufgabe 3", assigned_to_id=user2["id"])
        todo4 = manager.create_todo(title="Aufgabe 4")  # Keine Zuweisung
        
        # Filter nach Anna
        anna_todos = manager.filter_by_assignee(user1["id"])
        assert len(anna_todos) == 2
        assert all(t["assigned_to_id"] == user1["id"] for t in anna_todos)
        
        # Filter nach Max
        max_todos = manager.filter_by_assignee(user2["id"])
        assert len(max_todos) == 1
        assert max_todos[0]["title"] == "Aufgabe 3"
        
        # Filter nach keiner Zuweisung
        no_assignee_todos = manager.filter_by_assignee(None)
        assert len(no_assignee_todos) == 1
        assert no_assignee_todos[0]["title"] == "Aufgabe 4"

    def test_delete_todo_removes_user_if_unused(self):
        """Testet dass Benutzer gelöscht wird wenn kein TODO mehr zugewiesen ist."""
        manager = TodoManager(tempfile.mktemp())
        
        user = manager.add_user("Max Mustermann")
        
        todo1 = manager.create_todo(title="Aufgabe 1", assigned_to_id=user["id"])
        todo2 = manager.create_todo(title="Aufgabe 2", assigned_to_id=user["id"])
        
        # Benutzer sollte existieren
        assert manager.get_user(user["id"]) is not None
        
        # Einen TODO löschen
        manager.delete_todo(todo1["id"])
        
        # Noch ein TODO zugewiesen, Benutzer bleibt
        assert manager.get_user(user["id"]) is not None
        
        # Letzten TODO löschen
        manager.delete_todo(todo2["id"])
        
        # Benutzer sollte gelöscht sein
        assert manager.get_user(user["id"]) is None

    def test_delete_todo_keeps_user_if_still_used(self):
        """Testet dass Benutzer bleibt wenn noch TODOs zugewiesen sind."""
        manager = TodoManager(tempfile.mktemp())
        
        user = manager.add_user("Max Mustermann")
        
        todo1 = manager.create_todo(title="Aufgabe 1", assigned_to_id=user["id"])
        todo2 = manager.create_todo(title="Aufgabe 2", assigned_to_id=user["id"])
        
        # Einen TODO löschen
        manager.delete_todo(todo1["id"])
        
        # Benutzer sollte noch existieren
        assert manager.get_user(user["id"]) is not None
        
        # Alle TODOs löschen
        manager.delete_todo(todo2["id"])
        
        # Benutzer sollte gelöscht sein
        assert manager.get_user(user["id"]) is None
