import pytest

from logic import validate_session


def test_valid_session():
    validate_session("Python", 45, "Practiqué diccionarios.")


@pytest.mark.parametrize("minutes", [0, -10, 721, 2.5, True])
def test_invalid_duration(minutes):
    with pytest.raises(ValueError):
        validate_session("Python", minutes, "Practiqué funciones.")


@pytest.mark.parametrize("note", ["", "   ", "a" * 501])
def test_invalid_note(note):
    with pytest.raises(ValueError):
        validate_session("Coreano", 30, note)


def test_invalid_subject():
    with pytest.raises(ValueError):
        validate_session("Materia inexistente", 30, "Una actividad.")