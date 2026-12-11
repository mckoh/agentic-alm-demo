# Demo Repository für Agentic ALM

## Repository & OpenCode-Setup

1. **Verzeichnisstruktur im Repo anlegen:** Lege im offenen VS Code-Projekt eine klare Struktur an, damit der Agent weiß, wo Dokumentation und Code getrennt liegen:

```text
├── docs/
│   ├── 01_requirements.md    # Fachliche Anforderungen & User Stories
│   ├── 02_architecture.md    # Tech-Stack, Datenmodell, st.session_state-Schema
│   └── sprints/
│       ├── 01_sprint.md      # Sprint Backlog für Sprint 1
│       └── 02_sprint.md      # Sprint Backlog für Sprint 2
├── src/
│   ├── app.py                # Ausschließlich Streamlit-UI und State-Anbindung
│   └── logic.py              # Geschäftslogik, Datenverarbeitung & Validierung
├── tests/                   # Unit-Tests für src/logic.py (Dateinamen: test_*.py)
├── AGENTS.md                # Projektregeln & Leitplanken für OpenCode
├── pyproject.toml           # Abhängigkeiten (streamlit, pytest, black, flake8, mypy)
└── .venv/                   # Python-Umgebung (Python 3.12+)
```

2. **`AGENTS.md` (Projekt-Leitplanken) erstellen:** OpenCode liest automatisch eine `AGENTS.md` im Root-Verzeichnis ein. Definiere dort kurze, verbindliche Regeln.

3. **Modelle vorbereiten:** führe `ollama create devstral-opencode -f models/Modelfile_devstral` bzw. `ollama create qwen-opencode -f models/Modelfile_qwen` im Terminal aus, um ein Modell-Manifest mit erweitertem Kontext-Fenster und passender Temperatur zu erzeugen. Dieser Schritt ist optional, falls diese beiden Manifests `devstral-opencode` und `qwen-opencode` bereits von `ollama list` gelistet werden bzw. falls ein anderes Modell verwendet wird.

4. **`opencode.json` anpassen:** Falls ein anderes Modell verwendet werden soll, muss die Referenz im opencode Manifest verändert werden.

5. **Umgebung & Tools aktivieren:** Lege `.venv/` an und aktiviere `pre-commit` (installiert pytest, black, flake8, mypy).

6. **OpenCode im VS Code-Terminal starten:** Öffne das integrierte Terminal in VS Code und starte `opencode`. Prüfe ob die richtigen Modelle aktiv sind.

## Phase 2: Planung & Spezifikation (Plan Mode)

Wechsle in OpenCode mit **`Shift` + `Tab`-Taste** in den **Plan Mode** (schreibgeschützter Analyse- und Planungsmodus).

1. **Anforderungen erarbeiten (`docs/01_requirements.md`):** Gib OpenCode die Projektidee vor und lasse zunächst nur die Anforderungen formulieren. Wechsle nach Klärung der Fragen kurz in den **Build Mode** (`Shift`+`Tab`), lasse `docs/01_requirements.md` schreiben, prüfe die Datei im Editor und committe sie (`git commit -m "docs: add requirements"`). Hier noch ein Prompt-Beispiel:

> "Wir entwickeln eine Streamlit-App für [zur Verwaltung von Aufgaben durch Studierende]. Analysiere die Idee, stelle mir 3–5 gezielte Rückfragen zu unklaren Randbedingungen und erstelle danach einen Entwurf für `docs/01_requirements.md` mit funktionalen Anforderungen, Nicht-Zielen und Akzeptanzkriterien."

1. **App-Spezifikation & Architektur festlegen (`docs/02_architecture.md`):** Wechsle zurück in den **Plan Mode** (`Shift`+`Tab`) und leite aus den Anforderungen die technische Spezifikation ab:

> "Lies `@docs/01_requirements.md` und `@AGENTS.md`. Entwirf die technische Spezifikation für `docs/02_architecture.md`: Komponentenstruktur, `st.session_state`-Schema, Datenfluss und konkrete Arbeitspakete (Issues/Tasks) in sinnvoller Umsetzungsreihenfolge."

### Phase 3: Umsetzung (Build Mode)

Arbeite mit den Studierenden bewusst **inkrementell** (ein Arbeitspaket pro Prompt), anstatt die gesamte App auf einmal generieren zu lassen.

1. **Grundgerüst & Umgebung aufsetzen:** Im **Build Mode** (`Tab`):

> "Setze Arbeitspaket 1 aus `@docs/02_architecture.md` um: Erstelle die virtuelle Umgebung `.venv/`, aktiviere `pre-commit` (pytest, black, flake8, mypy), installiere `streamlit`, und baue ein lauffähiges Minimal-Skelett in `src/app.py`."

2. **Kernlogik & Tests vor UI-Feinschliff:** Lasse zuerst die Python-Logik inklusive Tests bauen, bevor Streamlit-Widgets hinzugefügt werden. OpenCode kann über sein Bash-Tool `pytest` selbstständig ausführen und Fehler iterativ beheben:

> "Implementiere die Kernlogik aus `@docs/02_architecture.md` in `src/logic.py` sowie passende Unit-Tests in `tests/test_logic.py`. Führe `pytest` aus, behebe Typfehler (`mypy`) und Linting-Fehler (`flake8`, `black`), bis alle Tests grün sind."

3. **Streamlit-UI anbinden & verifizieren:** Binde die getestete Logik an die Oberfläche an:

> "Verbinde `src/logic.py` mit der Oberfläche in `src/app.py` gemäß dem Session-State-Schema in `@docs/02_architecture.md`. Starte die App testweise im Headless-Modus oder prüfe auf Import-/Syntaxfehler. Führe `pytest`, `mypy` und `flake8` durch."

4. **Saubere ALM-Schleife pro Feature:** Für jedes weitere Feature gilt derselbe Takt:

* **Spezifikation anpassen** (falls sich Anforderungen ändern)
* **Implementieren & Testen** (OpenCode + `pytest` + manueller Check im Browser via `streamlit run src/app.py`)
* **Git-Commit** (kleine, nachvollziehbare Commits nach jedem grünen Inkrement, damit der Stand bei Halluzinationen des Modells jederzeit mit `git checkout` zurückgesetzt werden kann)
