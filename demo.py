"""Public preview. Only the current browser session owns its extra rows."""
from datetime import date, timedelta

import pandas as pd
import streamlit as st

from logic import SUBJECTS, validate_session

st.set_page_config(page_title="StudyBridge · Demo", layout="centered")

examples = [
    (0, "Python", 45, "Filtros con pandas", "Filtering with pandas"),
    (1, "Inglés", 30, "Entrevista de trabajo", "Job interview"),
    (1, "Coreano", 30, "Lectura en hangul", "Reading Hangul"),
    (2, "Python", 60, "Consultas SQL", "SQL queries"),
    (3, "Inglés", 45, "Conversación", "Conversation"),
    (4, "Coreano", 15, "Vocabulario", "Vocabulary"),
    (5, "Otro", 30, "Bocetos a lápiz", "Pencil sketches"),
    (5, "Inglés", 45, "Comprensión oral", "Listening practice"),
    (6, "Python", 45, "Pruebas con pytest", "Tests with pytest"),
]

title, language = st.columns([3, 1], vertical_alignment="center")
title.title("StudyBridge")
english = language.radio("Idioma / Language", ["ES", "EN"], horizontal=True,
                         index=int(st.query_params.get("lang") == "en"),
                         label_visibility="collapsed") == "EN"


def tr(es, en):
    return en if english else es


def duration(minutes):
    hours, minutes = divmod(int(minutes), 60)
    if not hours:
        return f"{minutes} min"
    return f"{hours} h {minutes} min" if minutes else f"{hours} h"


def reset():
    st.session_state.added = []
    st.session_state.subject_filter = "all"


if "added" not in st.session_state:
    reset()

today = date.today()
subjects = dict(zip(SUBJECTS, ["Python", "Korean", "English", "Other"] if english else SUBJECTS))
subjects["all"] = tr("Todas", "All")
st.caption(tr("Demo con datos ficticios · Los cambios se borran al recargar la página.",
              "Sample data · Reload the page to clear your changes."))
st.write(tr("¿A qué materia dedico más tiempo? Añade media hora de Python y mira cómo cambia el gráfico.",
            "Which subject takes up most of my time? Add half an hour of Python and watch the chart change."))


def add_session(subject, minutes, es, en):
    validate_session(subject, minutes, es)
    st.session_state.added.append((0, subject, minutes, es, en))
    st.session_state.subject_filter = "all"


quick, clear = st.columns([2, 1])
quick.button(tr("+ 30 min de Python", "+ 30 min of Python"), type="primary",
             on_click=add_session, args=("Python", 30, "Práctica de funciones", "Function practice"))
clear.button(tr("Reiniciar demo", "Reset demo"), on_click=reset)

with st.expander(tr("Registrar otra sesión", "Log a different session")):
    with st.form("new", clear_on_submit=True):
        subject = st.selectbox(tr("Materia", "Subject"), SUBJECTS, format_func=subjects.get)
        minutes = st.number_input(tr("Minutos", "Minutes"), 1, 720, 30)
        note = st.text_input(tr("¿Qué aprendiste?", "What did you learn?"), max_chars=500)
        if st.form_submit_button(tr("Guardar sesión", "Save session")):
            try:
                add_session(subject, minutes, note.strip(), note.strip())
            except ValueError as error:
                st.error(tr(str(error), "Enter a short study note."))
            else:
                st.success(tr("Sesión añadida", "Session added"))

rows = [
    (today - timedelta(days=offset), subject, minutes, tr(es, en))
    for offset, subject, minutes, es, en in [*reversed(st.session_state.added), *examples]
]
data = pd.DataFrame(rows, columns=["date", "subject", "minutes", "note"])
selected = st.radio(tr("Filtrar por materia", "Filter by subject"), ["all", *SUBJECTS],
                    format_func=subjects.get, horizontal=True, key="subject_filter")
if selected != "all":
    data = data[data.subject == selected].copy()
data["subject"] = data.subject.map(subjects)

total, sessions, days = st.columns(3)
total.metric(tr("Tiempo de estudio", "Study time"), duration(data.minutes.sum()))
sessions.metric(tr("Sesiones", "Sessions"), len(data))
days.metric(tr("Días de estudio", "Study days"), data.date.nunique())

for label, value in data.groupby("subject").minutes.sum().sort_values(ascending=False).items():
    st.progress(float(value / data.minutes.sum()), text=f"{label} · {duration(value)}")

st.subheader(tr("Historial", "History"))
data.columns = (["Date", "Subject", "Minutes", "Notes"] if english
                else ["Fecha", "Materia", "Minutos", "Aprendizaje"])
st.dataframe(data, hide_index=True, width="stretch")
st.download_button(tr("Descargar selección en CSV", "Download selection as CSV"),
                   data.to_csv(index=False).encode("utf-8-sig"), "studybridge.csv", "text/csv")
st.link_button(tr("Ver proyecto en GitHub", "View project on GitHub"),
               "https://github.com/anas-bb/studybridge-tracker")
