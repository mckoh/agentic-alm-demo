# Technology Stack für dieses Projekt

* **Tech-Stack:** Python 3.12+, Streamlit, pip mit .venv.
* **Architektur:** Trennung von UI-Code (src/app.py) und Geschäftslogik (src/logic.py), damit die Logik unit-testbar bleibt.
* **Workflow-Regel:** Keine Code-Änderungen vornehmen, solange keine freigegebene Spezifikation unter docs/ existiert.
* **Logging:** Dokumentiere jeden meiner Prompts 1:1 (wortwörtlich) in log/prompt.md.
* **Docker:** Bereite die App nicht auf Docker vor.
* **Github:** Bereite das Github Repo nicht auf die Zusammenarbeit mit anderen Entwicklern vor (z.B. CHANGELOG.md oder CONTRIBUTING.md).
* **Grafiken in Dokumentation:** Führe alle Grafiken innerhalb der Dokumentation in Mermaid aus.
* **Tests:** Führe beim Testen die py-Dateien in test/ mit .venv aus.
