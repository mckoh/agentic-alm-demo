"""Streamlit UI für TODO-Verwaltung."""

import streamlit as st
from logic import TodoManager


def main():
    """Hauptfunktion der Streamlit App."""
    
    # Initialisierung des TodoManagers
    todo_manager = TodoManager()
    
    # Header
    st.header("TODO Manager")
    st.subheader(f"Version 1.0 | Letzter Save: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    
    # Sidebar mit Filtern
    with st.sidebar:
        st.title("Filter")
        
        # Status-Filter
        show_all = st.checkbox("Alle anzeigen", value=True)
        show_open = st.checkbox("Nur offene TODOs", value=False)
        show_completed = st.checkbox("Nur abgeschlossene TODOs", value=False)
        
        # Prioritäts-Filter
        priority_filter = st.selectbox(
            "Priorität",
            ["Alle", "Low", "Medium", "High"]
        )
        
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
                key="new_title"
            )
            
            description = st.text_area(
                "Beschreibung (optional)",
                placeholder="Zusätzliche Details...",
                key="new_description"
            )
        
        with col2:
            priority = st.selectbox(
                "Priorität",
                ["Low", "Medium", "High"],
                index=1,  # Default: Medium
                key="new_priority"
            )
        
        submitted = st.form_submit_button("TODO erstellen")
        
        if submitted and title.strip():
            todo_manager.create_todo(
                title=title.strip(),
                description=description.strip() if description else None,
                priority=priority
            )
            st.success("TODO erstellt!")
    
    # TODO-Liste anzeigen
    todos = todo_manager.get_todos()
    
    # Filter anwenden
    filtered_todos = todos
    
    if show_open and show_completed:
        filtered_todos = []  # Keine Filterung, wenn beide Checkboxen aktiv sind
    elif show_open:
        filtered_todos = todo_manager.filter_by_status("open")
    elif show_completed:
        filtered_todos = todo_manager.filter_by_status("completed")
    
    if priority_filter != "Alle":
        filtered_todos = todo_manager.filter_by_priority(priority_filter)
    
    if search_query:
        filtered_todos = todo_manager.search_todos(search_query)
    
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
        file_name=f"todos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )
    
    pdf_data = create_pdf_export(todos)
    st.download_button(
        label="📄 PDF exportieren",
        data=pdf_data,
        file_name=f"todos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
        mime="application/pdf"
    )
    
    # Backup/Restore
    st.subheader("Backup & Restore")
    
    backup_json = create_backup_json(todos)
    st.download_button(
        label="💾 JSON Backup erstellen",
        data=backup_json,
        file_name=f"todos_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
        mime="application/json"
    )


def render_todo_card(todo: dict, manager: TodoManager):
    """Rendert eine TODO-Karte."""
    
    # Status-Icon
    status_icon = "✅" if todo["status"] == "completed" else "⏳"
    
    # Prioritäts-Farbe
    priority_colors = {
        "high": "#ef4444",  # Rot
        "medium": "#f59e0b",  # Gelb
        "low": "#22c55e"  # Grün
    }
    
    priority_color = priority_colors.get(todo["priority"], "#6b7280")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        if todo["status"] == "completed":
            st.markdown(f"**{todo['title']}** ~~{todo.get('description', '')}~~", unsafe_allow_html=True)
        else:
            st.markdown(f"**{todo['title']}**")
        
        if todo.get("description"):
            st.caption(todo["description"])
    
    with col2:
        # Prioritäts-Indikator
        st.markdown(
            f'<span style="color:{priority_color}; font-size:0.8em;">⚡ {todo["priority"].capitalize()}</span>',
            unsafe_allow_html=True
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
                confirm_delete = st.session_state.get(f"confirm_{todo['id']}", False)
                
                if confirm_delete:
                    manager.delete_todo(todo["id"])
                    st.success("TODO gelöscht!")
                    st.rerun()
                else:
                    st.session_state[f"confirm_{todo['id']}] = True
                    st.warning("Bestätigen Sie das Löschen.")


def edit_todo(todo: dict, manager: TodoManager):
    """Bearbeitet einen TODO."""
    
    with st.form(key="edit_form"):
        col1, col2 = st.columns([3, 1])
        
        with col1:
            title = st.text_input(
                "Titel",
                value=todo["title"],
                key=f"edit_title_{todo['id']}"
            )
            
            description = st.text_area(
                "Beschreibung (optional)",
                value=todo.get("description", ""),
                key=f"edit_desc_{todo['id']}"
            )
        
        with col2:
            priority = st.selectbox(
                "Priorität",
                ["Low", "Medium", "High"],
                index=["Low", "Medium", "high"].index(todo["priority"]),
                key=f"edit_priority_{todo['id']}"
            )
        
        submitted = st.form_submit_button("Speichern")
        
        if submitted and title.strip():
            try:
                manager.update_todo(
                    todo["id"],
                    title=title.strip(),
                    description=description.strip() if description else None,
                    priority=priority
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
    output.write("ID,Titel,Beschreibung,Priorität,Status,Erstellt,Aktualisiert\n")
    
    # Daten
    for todo in todos:
        description = todo.get("description", "") or ""
        status = "Abgeschlossen" if todo["status"] == "completed" else "Offen"
        
        output.write(f'{todo["id"]},"{todo["title"]}","{description}","{todo["priority"]}","{status}",{todo["created_at"]},{todo["updated_at"]}\n')
    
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
            "low": colors.green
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
        status_text = "✅ Abgeschlossen" if todo["status"] == "completed" else "⏳ Offen"
        c.setFillColor(colors.gray)
        c.drawString(50, y + 45, status_text)
        
        y += 60
        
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
