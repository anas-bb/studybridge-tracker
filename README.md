# StudyBridge

**StudyBridge** is a lightweight study-session tracker built with Streamlit. Log what you studied, review time spent by subject, and export filtered session history as CSV. Session data is stored locally in SQLite.

## Tech stack

- Python
- Streamlit — interactive web interface
- pandas — tabular summaries and CSV export
- SQLite — local session storage (`sqlite3`, included with Python)
- pytest — unit tests for session validation

## Key features

- Record a study date, subject, duration, and a short learning note.
- Validate subjects, whole-number durations (1–720 minutes), and non-empty notes up to 500 characters after trimming whitespace before saving.
- Filter the history by subject.
- See total hours, session count, and active study days, with a chart of hours by subject.
- Download the filtered history as a CSV file.
- Keep the database on the local machine; the database file is excluded from Git.

## Project structure

```text
studybridge-tracker/
├── app.py                 # Streamlit interface and SQLite operations
├── logic.py               # Session validation rules
├── test_logic.py          # Unit tests for validation
├── requirements.txt       # Runtime dependencies
├── requirements-dev.txt   # Test/development dependencies
├── .gitignore
└── studybridge.db         # Created locally; ignored by Git
```

## Run locally

Python 3.10 or newer is recommended.

1. Clone the repository and enter the project directory:

   ```bash
   git clone https://github.com/anas-bb/studybridge-tracker.git
   cd studybridge-tracker
   ```

2. Create and activate a virtual environment.

   **Windows PowerShell:**

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **macOS / Linux:**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install the application dependencies and start Streamlit:

   ```bash
   python -m pip install -r requirements.txt
   streamlit run app.py
   ```

4. Open the local URL printed by Streamlit. The app creates `studybridge.db` beside `app.py` when it first runs.

## Run the unit tests

Install the development dependencies and run the test suite from the project directory:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -v
```

`test_logic.py` tests valid input and rejection of unsupported subjects, invalid durations (including non-integers), and empty notes or notes longer than 500 characters after trimming whitespace. The tests exercise the validation logic without accessing the local database.

## Future improvements

- Add tests for database persistence and CSV export.
- Allow users to manage their own subject list.
- Add date-range summaries and weekly study goals.
- Make the local database location configurable.
