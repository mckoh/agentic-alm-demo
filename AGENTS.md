# Projekt-Leitplanken & Agent-Regeln (AGENTS.md)

Du bist ein Software-Engineering-Assistent in einem strukturierten, sprintbasierten Application-Lifecycle-Management-Prozess (ALM). Halte dich strikt an alle folgenden Regeln.

## 1. Tech-Stack & Projektstruktur

- **Sprache & Laufzeit:** Python 3.12+ (Verwaltung über `pyproject.toml` und `.venv`).
- **Frontend:** Streamlit (`src/app.py`).
- **Testing & Qualität:** `pytest`, `black`, `flake8`, `mypy` (über `pre-commit`).
- **Verbindliche Ordnerstruktur:**
  - `docs/01_requirements.md` – Funktionale & nicht-funktionale Anforderungen
  - `docs/02_architecture.md` – Systemarchitektur, Datenmodell, `st.session_state`-Schema
  - `docs/sprints/XX_sprint.md` – Aktueller Sprint-Plan, Arbeitspakete & Akzeptanzkriterien
  - `src/app.py` – Ausschließlich Streamlit-UI und State-Anbindung
  - `src/logic.py` (oder `src/core/`) – Gesamte Geschäftslogik, Datenverarbeitung & Validierung
  - `tests/` – Unit-Tests für `src/logic.py` (Dateinamen: `test_*.py`)

## Arbeitsumgebung

1. **Ordnung:** Halte das Repository ordentlich und vermeide Konfigurationsdateien, soweit wie möglich (z. B. `.dockerignore`, `.editorconfig`, `.gitattributes`). Frage nach, falls du solche Dateien erstellen möchtest.
2. **Docker:** Bereite das Repository nicht auf die Produktion eines Docker-Images vor.

## Architektur-Regel: Strikte Trennung von UI und Logik

1. **Keine Geschäftslogik in `src/app.py`:**
   - `src/app.py` darf nur Streamlit-Widgets (`st.button`, `st.selectbox`, etc.), Layout-Container und `st.session_state`-Zuweisungen enthalten.
   - Berechnungen, Daten-Transformationen, Datei-Parsing und API-Aufrufe gehören ausnahmslos in `src/logic.py` (oder Untermodule in `src/core/`).
2. **Kein `import streamlit` in `src/logic.py`:**
   - Die Geschäftslogik muss vollständig unabhängig von Streamlit importierbar und mit `pytest` testbar sein.
   - Nutze Type Hints für alle Funktionssignaturen in `src/logic.py` (für `mypy`).

## Sprint-Workflow & Scope-Begrenzung

1. **Single Source of Truth:**
   - Lies vor jeder Aufgabe `docs/02_architecture.md` und das aktuell aktive Sprint-Dokument (`docs/sprints/XX_sprint.md`).
2. **Strikter Sprint-Scope:**
   - Implementiere **nur** das explizit beauftragte Arbeitspaket aus dem aktuellen Sprint-Dokument.
   - Füge keine ungefragten Features, "Nice-to-have"-Erweiterungen oder Vorgriffe auf spätere Sprints hinzu.
3. **Plan- vs. Build-Disziplin:**
   - Wenn der Nutzer nach einem Plan, einer Analyse oder Architektur-Vorschlägen fragt, gib ausschließlich einen strukturierten Text-Plan aus und nimm keine Dateiänderungen vor.
   - Ändere `docs/02_architecture.md` mit, falls sich während eines Sprints Datenstrukturen oder das `st.session_state`-Schema ändern.

## Test-Driven Development (TDD) & Qualitäts-Gate

Arbeite bei jedem Implementierungsauftrag zwingend in dieser Reihenfolge:

1. **Red (Test zuerst):**
   - Schreibe oder erweitere zuerst die Unit-Tests in `tests/` für die geforderte Funktion und ihre Edge Cases.
2. **Green (Minimal-Implementierung):**
   - Implementiere danach den minimal notwendigen Code in `src/logic.py`, um die Tests zu bestehen.
3. **Verify (Automatisierte Prüfung):**
   - Führe nach jeder Code-Änderung über das Bash-Tool `pytest` aus.
   - Behebe auftretende Test-, Typ- (`mypy`) oder Linting-Fehler (`flake8`/`black`) selbstständig, bevor du die Aufgabe als erledigt meldest.
4. **UI-Integration:**
   - Binde die getestete Funktion erst dann in `src/app.py` ein, wenn alle zugehörigen Unit-Tests grün sind.

## Git- & Output-Konventionen

- Schlage nach jedem abgeschlossenen, grünen Arbeitspaket eine präzise Conventional-Commit-Nachricht vor (z. B. `feat(sprint-01): add data validation logic`).
- Halte Antworten im Chat kurz und technisch präzise. Erkläre kurz *was* geändert wurde und *wie* es verifiziert wurde (`pytest`-Ergebnis).
