# Norsk statsborgerskapstest – øvingsquiz

A multiple-choice quiz web application built with Python and Streamlit for practising the Norwegian citizenship test.

## Requirements

- Python 3.10 or newer

## Installation

```bash
pip install -r requirements.txt
```

## Running the application

```bash
streamlit run app.py
```

The app will open automatically in your browser at `http://localhost:8501`.

## Adding questions

Edit `questions.json`. Each entry must follow this structure:

```json
{
  "question": "Your question text here?",
  "wrong_answers": ["Wrong option 1", "Wrong option 2"],
  "correct_answer": "The correct option"
}
```

The quiz randomly selects **32 questions** per session. The file must contain at least 32 entries.

## Project structure

```
app.py            # Streamlit application
questions.json    # Question bank
requirements.txt  # Python dependencies
README.md         # This file
```

