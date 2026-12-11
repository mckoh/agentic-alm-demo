# Fachliche Anforderungen & User Stories

## 1. Überblick

Eine Streamlit-Anwendung zum Verwalten persönlicher TODOs mit Prioritäten, Filtern und Export-Funktionen. Single-User-Lösung mit lokaler JSON-Persistenz.

---

## 2. Funktionale Anforderungen

### 2.1 TODO-Verwaltung

| ID | Anforderung | Beschreibung |
|----|-------------|---------------|
| FR-01 | TODO erstellen | Nutzer kann neue TODOs hinzufügen mit Titel, Priorität und optionaler Beschreibung |
| FR-02 | TODO bearbeiten | Nutzer kann existierende TODOs editieren (Titel, Beschreibung, Priorität) |
| FR-03 | TODO löschen | Nutzer kann TODOs entfernen |
| FR-04 | TODO Status ändern | Nutzer kann TODOs als "offen" oder "abgeschlossen" markieren |

### 2.2 Prioritäten

| ID | Anforderung | Beschreibung |
|----|-------------|---------------|
| FR-05 | Prioritätsverwaltung | TODOs können drei Prioritätsstufen haben: Low, Medium, High |
| FR-06 | Priorität visualisieren | Prioritäten werden farblich dargestellt (z.B. Rot/Gelb/Grün) |

### 2.4 Task-Zuweisung

| ID | Anforderung | Beschreibung |
|----|-------------|---------------|
| FR-07 | Zuweisung an Personen | TODOs können einer Person zugewiesen werden |
| FR-08 | Zuweisungs-Validierung | Nur existierende Benutzer können zugewiesen werden |
| FR-09 | Zuweisung visualisieren | Name der zugewiesenen Person wird angezeigt |

### 2.5 Filter & Suche

| ID | Anforderung | Beschreibung |
|----|-------------|---------------|
| FR-07 | Nach Status filtern | Nutzer kann nach "offen" oder "abgeschlossen" filtern |
| FR-08 | Nach Priorität filtern | Nutzer kann nach Prioritätsstufe filtern |
| FR-09 | Textsuche | Nutzer kann TODOs nach Titel/Beschreibung durchsuchen |

### 2.4 Export

| ID | Anforderung | Beschreibung |
|----|-------------|---------------|
| FR-10 | CSV-Export | Nutzer kann alle TODOs als CSV exportieren |
| FR-11 | PDF-Export | Nutzer kann alle TODOs als PDF exportieren |

### 2.5 Datenpersistenz

| ID | Anforderung | Beschreibung |
|----|-------------|---------------|
| FR-13 | JSON-Speicherung | TODO-Daten werden in einer JSON-Datei persistiert |
| FR-14 | Auto-Save | Änderungen werden automatisch gespeichert |
| FR-15 | Backup/Restore | Nutzer kann Daten exportieren und importieren |

---

## 3. Nicht-Ziele (Out of Scope)

- ❌ Benutzer-Registrierung/Login
- ❌ Multi-User/Kollaboration
- ❌ Drag-and-Drop-Funktionalität
- ❌ Push-Benachrichtigungen/Erinnerungen
- ❌ Dashboard mit komplexen Statistiken
- ❌ Integration mit externen Diensten (Slack, Email, etc.)

---

## 4. Akzeptanzkriterien

### AC-01: TODO-Erstellung
- [ ] Neue TODOs können mit Titel und Priorität angelegt werden
- [ ] Beschreibung ist optional
- [ ] Standard-Priorität ist "Medium"

### AC-02: TODO-Bearbeitung
- [ ] Alle Felder (Titel, Beschreibung, Priorität) sind editierbar
- [ ] Änderungen werden sofort sichtbar

### AC-03: TODO-Löschung
- [ ] Löschen bestätigt wird (Bestätigungspopup)
- [ ] Gelöschte TODOs erscheinen nicht mehr in der Liste

### AC-04: Status-Änderung
- [ ] TODOs können zwischen "offen" und "abgeschlossen" umgeschaltet werden
- [ ] Abgeschlossene TODOs sind optisch markiert (z.B. gestrichen)

### AC-05: Prioritäten
- [ ] Drei Stufen verfügbar: Low, Medium, High
- [ ] Visuelle Unterscheidung durch Farben

### AC-06: Task-Zuweisung
- [ ] TODOs können einer Person zugewiesen werden
- [ ] Nur existierende Benutzer können zugewiesen werden
- [ ] Name der zugewiesenen Person wird angezeigt

### AC-07: Filter & Suche
- [ ] Filter nach Status funktionieren
- [ ] Filter nach Priorität funktionieren
- [ ] Filter nach Zuweisung an Person funktioniert
- [ ] Textsuche findet in Titel und Beschreibung
- [ ] Kombinationen von Filtern sind möglich

### AC-07: Export CSV
- [ ] CSV-Export enthält alle TODO-Daten
- [ ] Format ist kompatibel mit Excel/Google Sheets

### AC-08: Export PDF
- [ ] PDF-Export erstellt lesbare TODO-Liste
- [ ] Prioritäten und Status sind im PDF sichtbar

### AC-09: Datenpersistenz
- [ ] Nach Änderungen werden Daten gespeichert
- [ ] App startet mit bestehenden TODOs (kein Verlust)

### AC-10: Backup/Restore
- [ ] JSON-Export ist möglich
- [ ] JSON-Import funktioniert und überschreibt bestehende Daten

---

## 5. User Stories

| US-ID | Beschreibung | Priorität |
|-------|---------------|-----------|
| US-01 | Als Nutzer möchte ich TODOs erstellen, damit ich Aufgaben nicht vergesse | High |
| US-02 | Als Nutzer möchte ich TODOs priorisieren, damit ich weiß, was zuerst erledigt wird | High |
| US-03 | Als Nutzer möchte ich abgeschlossene TODOs markieren, damit ich den Fortschritt sehe | Medium |
| US-04 | Als Nutzer möchte ich nach TODOs suchen, wenn ich viele habe | Medium |
| US-05 | Als Nutzer möchte ich meine TODOs exportieren, um sie in anderen Tools zu nutzen | Low |
| US-06 | Als Nutzer möchte ich TODOs an Personen zuweisen, damit Aufgaben verteilt werden | Medium |

---

## 6. Datenmodell (JSON)

```json
{
  "todos": [
    {
      "id": "uuid-v4",
      "title": "Einkauf machen",
      "description": "Milk, Bread, Eggs",
      "priority": "high",
      "status": "open",
      "assigned_to_id": "uuid-der-person",
      "assigned_to_name": "Max Mustermann",
      "created_at": "2024-12-11T10:30:00Z",
      "updated_at": "2024-12-11T10:30:00Z"
    }
  ]
}
```

---

## 7. Technische Randbedingungen

- Python 3.12+
- Streamlit als UI-Framework
- JSON für Datenpersistenz
- Trennung von UI (src/app.py) und Logik (src/logic.py)
- Unit-Tests für Geschäftslogik möglich
