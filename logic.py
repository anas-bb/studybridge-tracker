SUBJECTS = ("Python", "Coreano", "Inglés", "Otro")


def validate_session(subject: str, minutes: int, note: str) -> None:
    """Comprueba que una sesión contenga datos válidos."""
    if subject not in SUBJECTS:
        raise ValueError("Selecciona una materia válida.")

    if type(minutes) is not int or not 1 <= minutes <= 720:
        raise ValueError("La duración debe ser de 1 a 720 minutos enteros.")

    if not note.strip():
        raise ValueError("Describe brevemente lo que estudiaste.")

    if len(note.strip()) > 500:
        raise ValueError("La descripción no puede superar 500 caracteres.")