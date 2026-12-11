"""Streamlit UI für TODO-Verwaltung."""

import streamlit as st
import json
from logic import TodoManager
from datetime import datetime as dt


def main() -> None:
    """Hauptfunktion der Streamlit App."""

    # Initialisierung des TodoManagers
    todo_manager = TodoManager()

    # Header
    st.header("TODO Manager")
    last_save = dt.now().strftime("%Y-%m-%d %H:%M")
    st.subheader(f"Version 1.0 | Letzter Save: {last_save}")

    # Sidebar mit Filtern
    with st.sidebar:
        st.title("Filter")

        # Status-Filter
        show_open = st.checkbox("Nur offene TODOs", value=False)
        show_completed = st.checkbox("Nur abgeschlossene TODOs", value=False)

        # Prioritäts-Filter
        priority_filter = st.selectbox(
            "Priorität", ["Alle", "Low", "Medium", "High"]
        )

        # Benutzer-Verwaltung
        if todo_manager.get_all_users():
            user_list = todo_manager.get_all_users()

            # Button für Benutzer-Verwaltung
            if st.button("👥 Benutzer verwalten", use_container_width=True):
                st.subheader("Benutzerliste")

                for user in user_list:
                    st.write(f"• {user['name']} ({user['id']})")

                # Neuen Benutzer hinzufügen
                new_user_name = st.text_input("Neuen Benutzer hinzufügen:")
                if new_user_name and st.button(
                    "Hinzufügen", use_container_width=True
                ):
                    try:
                        todo_manager.add_user(new_user_name)
                        st.success(f"Benutzer '{new_user_name}' hinzugefügt!")
                        st.rerun()
                    except ValueError as e:
                        st.error(str(e))

        # Filter nach zugewiesener Person
        assignee_filter = st.selectbox(
            "Zuweisung", ["Alle", "Nach Person filtern"], index=0
        )
        if (
            assignee_filter == "Nach Person filtern"
            and todo_manager.get_all_users()
        ):
            user_list = todo_manager.get_all_users()
            assignee_options = ["Alle"] + [user["name"] for user in user_list]
            selected_assignee = st.selectbox(
                "Filter nach:", assignee_options, index=1
            )
            if selected_assignee != "Alle":
                # Finden der user_id
                for user in user_list:
                    if user["name"] == selected_assignee:
                        break

        # Suche
        search_query = st.text_input("Suche in Titeln und Beschreibungen...")

    # TODO-Erstellung/Bearbeitung
    st.subheader("Neuer TODO")

    with st.form(key="todo_form"):
        col1, col2 = st.columns([3, 1])

        with col1:
            title = st.text_input(
                "Titel",
                placeholder="z.B. Bericht schreiben...",
                key="new_title",
            )

            description = st.text_area(
                "Beschreibung (optional)",
                placeholder="Zusätzliche Details...",
                key="new_description",
            )

        with col2:
            priority = st.selectbox(
                "Priorität",
                ["Low", "Medium", "High"],
                index=1,  # Default: Medium
                key="new_priority",
            )

            # Benutzer-Verwaltung in Sidebar
            if todo_manager.get_all_users():
                user_list = todo_manager.get_all_users()
                assignee_options = ["Keine Zuweisung"] + [
                    f"{u['id']} - {u['name']}" for u in user_list
                ]
                assigned_to_id = st.selectbox(
                    "Zuweisen an",
                    assignee_options,
                    index=0,  # Default: Keine Zuweisung
                    key="new_assigned_to",
                )
                # Nur ID extrahieren wenn nicht "Keine Zuweisung"
                if assigned_to_id != "Keine Zuweisung":
                    new_assigned_to_id = assigned_to_id.split(" - ")[0]
                else:
                    new_assigned_to_id = None
            else:
                new_assigned_to_id = None

        submitted = st.form_submit_button("TODO erstellen")

        if submitted and title.strip():
            todo_manager.create_todo(
                title=title.strip(),
                description=description if description else None,
                priority=priority,
                assigned_to_id=new_assigned_to_id,
            )
            st.success("TODO erstellt!")

    # TODO-Liste anzeigen
    todos = todo_manager.get_todos()

    # Filter anwenden
    filtered_todos = todos

    if show_open and show_completed:
        filtered_todos = []
    elif show_open:
        filtered_todos = todo_manager.filter_by_status("open")
    elif show_completed:
        filtered_todos = todo_manager.filter_by_status("completed")

    if priority_filter != "Alle":
        filtered_todos = todo_manager.filter_by_priority(priority_filter)

    if search_query:
        filtered_todos = todo_manager.search_todos(search_query)

    # Filter nach Zuweisung anwenden
    if (
        assignee_filter == "Nach Person filtern"
        and todo_manager.get_all_users()
    ):
        user_list = todo_manager.get_all_users()
        selected_assignee = None
        for user in user_list:
            if user["name"] == assignee_filter:
                selected_assignee = user["id"]
                break
        if selected_assignee:
            filtered_todos = todo_manager.filter_by_assignee(selected_assignee)

    # TODOs rendern
    if filtered_todos:
        for todo in filtered_todos:
            render_todo_card(todo, todo_manager)
    else:
        st.info("Keine TODOs gefunden.")

    # Export-Funktionen
    st.subheader("Export")

    csv_data = create_csv_export(todos)
    st.download_button(
        label="📥 CSV exportieren",
        data=csv_data,
        file_name=f"todos_{dt.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv",
    )

    pdf_data = create_pdf_export(todos)
    st.download_button(
        label="📄 PDF exportieren",
        data=pdf_data,
        file_name=f"todos_{dt.now().strftime('%Y%m%d_%H%M%S')}.pdf",
        mime="application/pdf",
    )

    # Backup/Restore
    st.subheader("Backup & Restore")

    backup_json = create_backup_json(todos)
    st.download_button(
        label="💾 JSON Backup erstellen",
        data=backup_json,
        file_name=f"backup_{dt.now().strftime('%Y%m%d_%H%M%S')}.json",
        mime="application/json",
    )


def render_todo_card(todo: dict, manager: TodoManager) -> None:
    """Rendert eine TODO-Karte."""

    # Status-Icon
    status_icon = "✅" if todo["status"] == "completed" else "⏳"

    # Prioritäts-Farbe
    priority_colors = {
        "high": "#ef4444",  # Rot
        "medium": "#f59e0b",  # Gelb
        "low": "#22c55e",  # Grün
    }

    priority_color = priority_colors.get(todo["priority"], "#6b7280")

    col1, col2 = st.columns([3, 1])

    with col1:
        if todo["status"] == "completed":
            st.markdown(
                f"**{todo['title']}** ~~{todo.get('description')}~~",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(f"**{todo['title']}**")

        if todo.get("description"):
            st.caption(todo["description"])

        # Zuweisung anzeigen
        assigned_to_name = todo.get("assigned_to_name")
        if assigned_to_name:
            st.caption(f"👤 {assigned_to_name}")

    with col2:
        # Prioritäts-Indikator
        st.markdown(
            f'<span style="color:{priority_color}; '
            f'font-size:0.8em;">⚡ {todo["priority"]}</span>',
            unsafe_allow_html=True,
        )

        # Status-Icon
        st.caption(status_icon)

    # Aktionen
    with st.container():
        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("🔄 Editieren", key=f"edit_{todo['id']}"):
                edit_todo(todo, manager)

        with col2:
            if st.button("✅ Status ändern", key=f"status_{todo['id']}"):
                manager.toggle_status(todo["id"])
                st.success("Status geändert!")

        with col3:
            if st.button("🗑️ Löschen", key=f"delete_{todo['id']}"):
                confirm_delete = st.session_state.get(
                    f"confirm_{todo['id']}", False
                )

                if confirm_delete:
                    manager.delete_todo(todo["id"])
                    st.success("TODO gelöscht!")
                    st.rerun()
                else:
                    st.session_state[f"confirm_{todo['id']}"] = True
                    st.warning("Bestätigen Sie das Löschen.")


def edit_todo(todo: dict, manager: TodoManager) -> None:
    """Bearbeitet einen TODO."""

    with st.form(key="edit_form"):
        col1, col2 = st.columns([3, 1])

        with col1:
            title = st.text_input(
                "Titel", value=todo["title"], key=f"edit_title_{todo['id']}"
            )

            description = st.text_area(
                "Beschreibung (optional)",
                value=todo.get("description", ""),
                key=f"edit_desc_{todo['id']}",
            )

        with col2:
            priority = st.selectbox(
                "Priorität",
                ["Low", "Medium", "High"],
                index=["Low", "Medium", "high"].index(todo["priority"]),
                key=f"edit_priority_{todo['id']}",
            )

            # Zuweisung bearbeiten
            if manager.get_all_users():
                user_list = manager.get_all_users()
                assignee_options = ["Keine Zuweisung"] + [
                    f"{u['id']} - {u['name']}" for u in user_list
                ]
                current_assigned_to_id = todo.get("assigned_to_id")
                if current_assigned_to_id:
                    current_index = next(
                        (
                            i
                            for i, opt in enumerate(assignee_options)
                            if opt.startswith(current_assigned_to_id)
                        ),
                        0,
                    )
                else:
                    current_index = 0
                assigned_to_id = st.selectbox(
                    "Zuweisen an",
                    assignee_options,
                    index=current_index,
                    key=f"edit_assigned_to_{todo['id']}",
                )
                if assigned_to_id != "Keine Zuweisung":
                    new_assigned_to_id = assigned_to_id.split(" - ")[0]
                else:
                    new_assigned_to_id = None
            else:
                new_assigned_to_id = None

        submitted = st.form_submit_button("Speichern")

        if submitted and title.strip():
            try:
                manager.update_todo(
                    todo["id"],
                    title=title.strip(),
                    description=description.strip() if description else None,
                    priority=priority,
                    assigned_to_id=new_assigned_to_id,
                )
                st.success("TODO aktualisiert!")
                st.rerun()
            except ValueError as e:
                st.error(str(e))


def create_csv_export(todos: list) -> str:
    """Erstellt CSV-Daten für Export."""
    import io

    output = io.StringIO()

    # Header
    header = "ID,Titel,Beschr.,Prio,Status,Wer,Erstellt,Aktualisiert\n"
    output.write(header)

    # Daten
    for todo in todos:
        description = todo.get("description", "") or ""
        status = "Abgeschlossen" if todo["status"] == "completed" else "Offen"
        assigned_to = todo.get("assigned_to_name") or "-"

        a = todo["id"]
        b = todo["title"]
        c = description
        d = todo["priority"]
        e = status
        f = assigned_to
        g = todo["created_at"]
        h = todo["updated_at"]
        csv_line = f'{a},"{b}","{c}","{d}","{e}",{f},{g},{h}\n'
        output.write(csv_line)

    return output.getvalue()


def create_pdf_export(todos: list) -> bytes:
    """Erstellt PDF-Daten für Export."""
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.lib import colors

    c = canvas.Canvas("temp.pdf", pagesize=A4)
    width, height = A4

    y = 50

    # Header
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y, "TODO Liste")
    y += 30

    # TODOs
    for todo in todos:
        c.setFont("Helvetica-Bold", 12)
        priority_colors = {
            "high": colors.red,
            "medium": colors.yellow,
            "low": colors.green,
        }

        c.setFillColor(colors.black)
        c.drawString(50, y, f"{todo['title']}")

        if todo.get("description"):
            c.setFont("Helvetica", 10)
            c.drawString(50, y + 15, todo["description"])

        # Prioritäts-Indikator
        priority = todo["priority"]
        color = priority_colors.get(priority, colors.gray)
        c.setFillColor(color)
        c.setFont("Helvetica", 9)
        c.drawString(50, y + 30, f"⚡ {priority.capitalize()}")

        # Status
        status_text = (
            "✅ Abgeschlossen" if todo["status"] == "completed" else "⏳ Offen"
        )
        c.setFillColor(colors.gray)
        c.drawString(50, y + 45, status_text)

        # Zuweisung
        assigned_to = todo.get("assigned_to_name") or "-"
        c.setFont("Helvetica", 8)
        c.setFillColor(colors.darkgray)
        c.drawString(50, y + 60, f"👤 {assigned_to}")

        y += 75

        if y > height - 30:
            c.showPage()
            y = 50

    c.save()

    # Datei lesen und zurückgeben
    with open("temp.pdf", "rb") as f:
        pdf_data = f.read()

    import os

    os.remove("temp.pdf")

    return pdf_data


def create_backup_json(todos: list) -> str:
    """Erstellt JSON-Backup-Daten."""
    import io

    data = {"version": "1.0", "schema_date": "2024-12-11", "todos": todos}
    output = io.StringIO()
    json.dump(data, output, indent=2, ensure_ascii=False)

    return output.getvalue()


if __name__ == "__main__":
    main()
