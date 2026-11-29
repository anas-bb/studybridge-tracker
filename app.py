import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

from logic import SUBJECTS, validate_session


DB_PATH = Path(__file__).parent / "studybridge.db"


def initialize_database():
    """Crea la tabla si todavía no existe."""
    with closing(sqlite3.connect(DB_PATH)) as connection:
        with connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    study_date TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    minutes INTEGER NOT NULL
                        CHECK(minutes BETWEEN 1 AND 720),
                    note TEXT NOT NULL
                )
            """)


def save_session(study_date, subject, minutes, note):
    """Valida y guarda una sesión usando parámetros SQL."""
    validate_session(subject, minutes, note)

    with closing(sqlite3.connect(DB_PATH)) as connection:
        with connection:
            connection.execute(
                """
                INSERT INTO sessions
                    (study_date, subject, minutes, note)
                VALUES (?, ?, ?, ?)
                """,
                (
                    study_date.isoformat(),
                    subject,
                    minutes,
                    note.strip(),
                ),
            )


def load_sessions():
    """Carga los registros en un DataFrame."""
    with closing(sqlite3.connect(DB_PATH)) as connection:
        return pd.read_sql_query(
            """
            SELECT id, study_date, subject, minutes, note
            FROM sessions
            ORDER BY study_date DESC, id DESC
            """,
            connection,
        )


st.set_page_config(
    page_title="StudyBridge",
    page_icon="📚",
    layout="wide",
)

initialize_database()

st.title("📚 StudyBridge")
st.write("Registra tu aprendizaje y descubre tus hábitos de estudio.")

with st.sidebar:
    st.header("Nueva sesión")

    with st.form("session_form", clear_on_submit=True):
        study_date = st.date_input(
            "Fecha",
            value=date.today(),
            max_value=date.today(),
        )
        subject = st.selectbox("Materia", SUBJECTS)
        minutes = st.number_input(
            "Duración en minutos",
            min_value=1,
            max_value=720,
            value=30,
            step=5,
        )
        note = st.text_area(
            "¿Qué aprendiste?",
            max_chars=500,
            placeholder="Ejemplo: practiqué funciones y listas en Python.",
        )
        submitted = st.form_submit_button("Guardar sesión")

    if submitted:
        try:
            save_session(study_date, subject, int(minutes), note)
        except ValueError as error:
            st.error(str(error))
        else:
            st.success("Sesión guardada.")

data = load_sessions()

if data.empty:
    st.info("Registra tu primera sesión para comenzar.")
else:
    selected_subject = st.selectbox(
        "Filtrar por materia",
        ("Todas",) + SUBJECTS,
    )

    if selected_subject == "Todas":
        filtered = data.copy()
    else:
        filtered = data[data["subject"] == selected_subject].copy()

    if filtered.empty:
        st.info("Todavía no hay sesiones para esta materia.")
    else:
        total_minutes = int(filtered["minutes"].sum())
        active_days = filtered["study_date"].nunique()

        column1, column2, column3 = st.columns(3)
        column1.metric("Horas registradas", f"{total_minutes / 60:.1f}")
        column2.metric("Sesiones", len(filtered))
        column3.metric("Días con estudio", active_days)

        st.subheader("Horas por materia")
        hours_by_subject = (
            filtered.groupby("subject")["minutes"]
            .sum()
            .div(60)
            .rename("Horas")
        )
        st.bar_chart(hours_by_subject)

        st.subheader("Historial")
        st.dataframe(
            filtered.rename(
                columns={
                    "id": "ID",
                    "study_date": "Fecha",
                    "subject": "Materia",
                    "minutes": "Minutos",
                    "note": "Aprendizaje",
                }
            ),
            hide_index=True,
            use_container_width=True,
        )

        st.download_button(
            label="Descargar registros filtrados",
            data=filtered.to_csv(index=False).encode("utf-8-sig"),
            file_name="studybridge_sessions.csv",
            mime="text/csv",
        )

st.caption(
    "El tiempo registrado mide dedicación, no demuestra por sí solo "
    "el dominio de una materia."
)