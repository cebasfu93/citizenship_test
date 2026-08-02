import json
import os
import random

import streamlit as st

QUESTIONS_FILE = "questions.json"
QUIZ_SIZE = 32
LABELS = ["A", "B", "C"]


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def load_questions(filepath: str) -> list[dict]:
    """Load and validate questions from a JSON file."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Questions file not found: '{filepath}'")

    try:
        with open(filepath, encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in '{filepath}': {exc}") from exc

    if not isinstance(data, list):
        raise TypeError("Questions file must contain a JSON array at the top level.")

    for i, item in enumerate(data):
        if not isinstance(item, dict):
            raise TypeError(f"Item {i} is not an object.")
        for key in ("question", "correct_answer", "wrong_answers"):
            if key not in item:
                raise ValueError(f"Item {i} is missing required field '{key}'.")
        if not isinstance(item["wrong_answers"], list) or len(item["wrong_answers"]) != 2:
            raise ValueError(f"Item {i}: 'wrong_answers' must be a list of exactly 2 strings.")

    return data


# ---------------------------------------------------------------------------
# Session initialisation
# ---------------------------------------------------------------------------

def init_session(all_questions: list[dict]) -> None:
    """Populate session state for a fresh quiz run."""
    selected = random.sample(all_questions, QUIZ_SIZE)

    quiz_questions = []
    for q in selected:
        options = q["wrong_answers"] + [q["correct_answer"]]
        random.shuffle(options)
        correct_index = options.index(q["correct_answer"])
        quiz_questions.append({
            "question": q["question"],
            "options": options,
            "correct_index": correct_index,
            "selected_index": None,
        })

    st.session_state.quiz_questions = quiz_questions
    st.session_state.current_index = 0
    st.session_state.page = "quiz"
    st.session_state.warning = False


def reset_to_landing() -> None:
    """Clear all quiz state and return to the landing page."""
    for key in ("quiz_questions", "current_index", "page", "warning"):
        st.session_state.pop(key, None)


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

def page_landing(all_questions: list[dict]) -> None:
    st.title("Norsk statsborgerskapstest – øvingsquiz")
    st.write(
        "Testen inneholder **32 tilfeldig utvalgte spørsmål** fra spørsmålsbanken. "
        "For hvert spørsmål velger du ett av tre svaralternativer (A, B eller C)."
    )
    st.write(f"Spørsmålsbank: **{len(all_questions)} spørsmål** tilgjengelig.")

    if st.button("Start quiz", type="primary"):
        if len(all_questions) < QUIZ_SIZE:
            st.error(
                f"Spørsmålsbanken inneholder kun {len(all_questions)} spørsmål, "
                f"men det kreves minst {QUIZ_SIZE}. "
                "Legg til flere spørsmål i questions.json og prøv igjen."
            )
        else:
            init_session(all_questions)
            st.rerun()


def page_quiz() -> None:
    questions = st.session_state.quiz_questions
    idx = st.session_state.current_index
    q = questions[idx]
    total = len(questions)

    st.progress((idx) / total, text=f"Spørsmål {idx + 1} av {total}")
    st.subheader(f"Spørsmål {idx + 1}")
    st.write(q["question"])

    radio_options = [f"**{LABELS[i]}** – {q['options'][i]}" for i in range(3)]

    # Determine the current selection index for the radio widget
    current_selection = q["selected_index"]
    radio_index = current_selection  # None means no pre-selection

    chosen = st.radio(
        "Velg ditt svar:",
        options=range(3),
        format_func=lambda i: radio_options[i],
        index=radio_index,
        key=f"radio_{idx}",
    )

    # Persist the selection immediately (radio always returns a value once rendered)
    if chosen is not None:
        st.session_state.quiz_questions[idx]["selected_index"] = chosen

    if st.session_state.get("warning"):
        st.warning("Du må velge et svar før du kan gå videre.")

    is_last = idx == total - 1
    button_label = "Fullfør" if is_last else "Neste"

    if st.button(button_label, type="primary"):
        if st.session_state.quiz_questions[idx]["selected_index"] is None:
            st.session_state.warning = True
            st.rerun()
        else:
            st.session_state.warning = False
            if is_last:
                st.session_state.page = "results"
            else:
                st.session_state.current_index += 1
            st.rerun()


def page_results() -> None:
    questions = st.session_state.quiz_questions
    total = len(questions)
    correct_count = sum(
        1 for q in questions if q["selected_index"] == q["correct_index"]
    )
    percentage = correct_count / total * 100

    st.title("Resultater")
    col1, col2 = st.columns(2)
    col1.metric("Riktige svar", f"{correct_count} / {total}")
    col2.metric("Score", f"{percentage:.1f} %")

    st.divider()

    for i, q in enumerate(questions):
        selected_idx = q["selected_index"]
        correct_idx = q["correct_index"]
        is_correct = selected_idx == correct_idx

        icon = "✅" if is_correct else "❌"
        with st.expander(f"{icon} Spørsmål {i + 1}: {q['question']}"):
            for j, option in enumerate(q["options"]):
                prefix = LABELS[j]
                if j == correct_idx and j == selected_idx:
                    st.markdown(f"**{prefix}. {option}** ✅ *(ditt svar – riktig)*")
                elif j == correct_idx:
                    st.markdown(f"**{prefix}. {option}** ✅ *(riktig svar)*")
                elif j == selected_idx:
                    st.markdown(f"~~{prefix}. {option}~~ ❌ *(ditt svar)*")
                else:
                    st.markdown(f"{prefix}. {option}")

    st.divider()
    if st.button("Tilbake til startsiden", type="primary"):
        reset_to_landing()
        st.rerun()


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    st.set_page_config(page_title="Norsk statsborgerskapstest", page_icon="🇳🇴", layout="centered")

    try:
        all_questions = load_questions(QUESTIONS_FILE)
    except (FileNotFoundError, ValueError) as exc:
        st.error(f"Kunne ikke laste spørsmålsfilen: {exc}")
        st.stop()

    page = st.session_state.get("page", "landing")

    if page == "landing":
        page_landing(all_questions)
    elif page == "quiz":
        page_quiz()
    elif page == "results":
        page_results()
    else:
        reset_to_landing()
        st.rerun()


if __name__ == "__main__":
    main()
