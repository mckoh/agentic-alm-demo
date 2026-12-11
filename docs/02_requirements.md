# Tech-Stack, Datenmodell, UI-Aufbau

## 1. Tech-Stack

### 1.1 Sprachen & Frameworks

| Komponente | Technologie | Version | Begründung |
|------------|-------------|---------|------------|
| Programmiersprache | Python | 3.12+ | Moderne Features, Typ-Hinting, Streamlit-Unterstützung |
| UI-Framework | Streamlit |最新版 | Rapid Prototyping, interaktive Apps |
| Datenpersistenz | JSON | - | Einfach, plattformunabhängig, leicht zu debuggen |

### 1.2 Abhängigkeiten

```text
# Core
streamlit>=1.30.0
python-dotenv>=1.0.0

# Datenverarbeitung
pandas>=2.0.0
openpyxl>=3.1.0

# PDF-Export
reportlab>=4.0.0
fpdf2>=2.7.0

# Entwicklung
pytest>=7.4.0
black>=23.0.0
flake8>=6.1.0
mypy>=1.5.0
```

### 1.3 Projektstruktur

```mermaid
graph TD
    Root[agentic-alm-demo/] --> src[src/]
    Root --> docs[docs/]
    Root --> tests[tests/]
    Root --> data[data/]
    Root --> log[log/]
    
    src --> app_py[src/app.py<br/>UI-Code]
    src --> logic_py[src/logic.py<br/>Geschäftslogik]
    
    docs --> req_01[01_requirements.md]
    docs --> req_02[02_requirements.md]
    
    tests --> test_logic[test_logic.py<br/>Unit-Tests]
    
    data --> todos_json[todos.json<br/>Persistente Daten]
```

---

## 2. Datenmodell

### 2.1 JSON-Schema (todos.json)

```json
{
  "version": "1.0",
  "schema_date": "2024-12-11",
  "todos": [
    {
      "id": "uuid-v4-string",
      "title": "string (required)",
      "description": "string (optional)",
      "priority": "low | medium | high",
      "status": "open | completed",
      "assigned_to_id": "uuid-v4-string (optional)",
      "assigned_to_name": "string (optional, derived from assigned_to_id)",
      "created_at": "ISO-8601 timestamp",
      "updated_at": "ISO-8601 timestamp"
    }
  ]
}
```

### 2.2 Felder im Detail

| Feld | Typ | Pflicht | Beschreibung |
|------|-----|---------|---------------|
| `id` | string (UUID) | Ja | Eindeutiger Identifier für den TODO |
| `title` | string | Ja | Kurze Titelzeile des TODOs |
| `description` | string | Nein | Detaillierte Beschreibung (optional) |
| `priority` | enum | Ja | Eine von: low, medium, high |
| `status` | enum | Ja | Eine von: open, completed |
| `assigned_to_id` | string (UUID) | Nein | ID der zugewiesenen Person (optional) |
| `assigned_to_name` | string | Nein | Name der zugewiesenen Person (abgeleitet) |
| `created_at` | timestamp | Ja | Erstellungszeitpunkt (ISO-8601) |
| `updated_at` | timestamp | Ja | Letzter Änderungszeitpunkt (ISO-8601) |

### 2.3 Datenpfad

```
data/todos.json
```

**Standort:** Relative zum Projektroot, außerhalb von `src/` und `tests/`.

---

## 3. UI-Aufbau (Streamlit)

### 3.1 Layout-Struktur

```mermaid
flowchart TD
    subgraph App["TODO Manager App"]
        Header[Header<br/>App-Titel + Export-Menü]
        
        subgraph Filter["Filter-Sektion"]
            StatusFilter[Status-Filter<br/>Checkbox]
            PriorityFilter[Prioritäts-Filter<br/>Selectbox]
            AssigneeFilter[Zuweisungs-Filter<br/>Selectbox/None]
            Suche[Suche<br/>Textfeld]
        end
        
        subgraph TodoListe["TODO-Liste"]
            Card1[TODO-Karte 1<br/>Titel + Beschreibung<br/>Priorität + Status + Assignee<br/>Aktionen: Editieren/Löschen/Status]
            Card2[TODO-Karte 2]
        end
        
        Footer[Footer<br/>Letzter Save + Version]
    end
    
    Header --> Filter
    Filter --> TodoListe
    TodoListe --> Footer
```

### 3.2 Streamlit-Komponenten

| Komponente | Zweck |
|------------|-------|
| `st.header()` | App-Titel und Hauptüberschriften |
| `st.subheader()` | Sektionen innerhalb der App |
| `st.sidebar` | Filter- und Suchoptionen (optional) |
| `st.checkbox()` | Status-Filter (offen/abgeschlossen) |
| `st.selectbox()` | Prioritäts-Filter (low/medium/high) |
| `st.text_input()` | Textsuche |
| `st.dataframe()` | TODO-Liste als Tabelle (optional) |
| `st.button()` | Aktionen: Export, Backup, Restore |
| `st.download_button()` | CSV/PDF Export |
| `st.form()` | TODO-Erstellung/Bearbeitung (mit Validierung) |

### 3.3 UI-Sektionen

#### 3.3.1 Header
- App-Titel: "TODO Manager"
- Version-Info
- Export-Menü (CSV, PDF)

#### 3.3.2 Filter-Sektion
- Status-Checkbox: "Nur offene TODOs anzeigen"
- Prioritäts-Selectbox: Alle / Low / Medium / High
- Zuweisungs-Selectbox: Unzugewiesen / [Liste der Benutzer]
- Suchfeld: Live-Suche in Titeln und Beschreibungen

#### 3.3.3 TODO-Erstellung/Bearbeitung
- Formular mit Feldern: Titel, Beschreibung, Priorität, Assignee (optional)
- Status-Button: "Als abgeschlossen markieren"
- Speichern-Button (mit Validierung)

#### 3.3.4 TODO-Liste
- Dynamische Liste aller gefilterten TODOs
- Jede TODO-Karte zeigt:
  - Titel (fett) + Beschreibung (optional, kleiner)
  - Prioritäts-Indikator mit Farbe
  - Status-Icon (✓ für abgeschlossen)
  - Assignee-Name (falls zugewiesen)
  - Editieren/Löschen/Status-Buttons

#### 3.3.5 Footer
- "Letzter Save: [Zeitstempel]"
- App-Version

---

## 4. Architektur-Trennung

### 4.1 src/app.py (UI)

```python
import streamlit as st
from logic import TodoManager, get_todos, save_todos

def main():
    # Initialisierung
    todo_manager = TodoManager()
    
    # Sidebar: Filter
    with st.sidebar:
        # ... Filter-Logik
    
    # Header
    st.header("TODO Manager")
    
    # TODO-Erstellung/Bearbeitung
    # ... Formulare
    
    # TODO-Liste anzeigen
    todos = get_todos()
    # ... Liste rendern
    
    # Export-Funktionen
    # ... CSV/PDF Export

if __name__ == "__main__":
    main()
```

### 4.2 src/logic.py (Geschäftslogik)

```python
import json
from datetime import datetime
from uuid import uuid4
from pathlib import Path
from typing import List, Dict, Optional

class TodoManager:
    def __init__(self, data_path: str = "data/todos.json"):
        self.data_path = Path(data_path)
    
    def get_todos(self) -> List[Dict]:
        # TODO laden und filtern
    
    def save_todos(self, todos: List[Dict]):
        # TODO speichern
    
    def create_todo(self, title: str, description: Optional[str] = None, 
                    priority: str = "medium", assigned_to_id: Optional[str] = None) -> Dict:
        # neuen TODO erstellen (mit optionaler Zuweisung an Person)
    
    def update_todo(self, todo_id: str, **kwargs) -> bool:
        # TODO aktualisieren (inkl. Zuweisung an Person)
    
    def delete_todo(self, todo_id: str) -> bool:
        # TODO löschen
    
    def toggle_status(self, todo_id: str) -> bool:
        # Status umschalten
    
    def filter_by_assignee(self, user_id: Optional[str]) -> List[Dict]:
        # Filter nach Zuweisung an Person (None = unzugewiesen)
```

### 4.3 tests/test_logic.py (Unit-Tests)

```python
import pytest
from logic import TodoManager

def test_create_todo():
    manager = TodoManager(":memory:")
    todo = manager.create_todo("Test", "Beschreibung", "high")
    assert todo["title"] == "Test"
    assert todo["priority"] == "high"

def test_update_todo():
    # ... Test für Updates

def test_delete_todo():
    # ... Test für Löschungen
```

---

## 5. Datenfluss

```mermaid
flowchart LR
    User[User Input] --> UI[Streamlit UI]
    UI --> Logic[TodoManager Logic]
    Logic --> Data[todos.json<br/>(Persistenz)]
```

---

## 6. Sicherheitsaspekte

- ✅ Keine externen APIs/Aufrufe
- ✅ Lokale JSON-Speicherung nur im Projektverzeichnis
- ✅ Input-Validierung in der Geschäftslogik
- ⚠️  CSV/PDF Export: Nutzer kann exportierte Daten bearbeiten (akzeptiertes Risiko)

---

## 7. Performance-Richtlinien

- Max. 1000 TODOs in einer JSON-Datei (empfohlen)
- Bei mehr als 500 TODOs: Backup vor Operationen erstellen
- JSON-Speicherung asynchron (nicht blockierend für UI)
