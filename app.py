"""Streamlit interface for the Hebrew anagram game, designed for older adults.

Run from the project root with: streamlit run app.py
"""

import html
import logging
import random
from collections.abc import Collection, Sequence
from pathlib import Path
from typing import Final, Literal

import streamlit as st

from anagram_game.anagrams import (
    AnagramIndex,
    AnswerResult,
    AnswerStatus,
    Puzzle,
    build_anagram_index,
    check_answer,
    choose_hint,
    create_puzzle,
)
from anagram_game.config import MAX_WORD_LENGTH, MIN_WORD_LENGTH, WORDS_FILE
from anagram_game.word_database import WordDatabaseError, load_words

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)

MessageTone = Literal["success", "gentle", "info", "error"]

STYLE_FILE: Final[Path] = Path(__file__).with_name("style.css")
RNG: Final[random.Random] = random.SystemRandom()

ANSWER: Final[str] = "answer"
PUZZLE: Final[str] = "puzzle"
SEEN_KEYS: Final[str] = "seen_keys"
FOUND_WORDS: Final[str] = "found_words"
RESULT: Final[str] = "result"
HINT: Final[str] = "hint"
SHOW_SOLUTION: Final[str] = "show_solution"

TITLE: Final[str] = "חידת מילים"
INSTRUCTION: Final[str] = "מצאו מילה שאפשר להרכיב מכל האותיות"
GENTLE_FEEDBACK: Final[dict[AnswerStatus, str]] = {
    AnswerStatus.EMPTY: "כתבו מילה בתיבה, ואז לחצו על ״בדיקה״.",
    AnswerStatus.NOT_HEBREW: (
        "אפשר לכתוב רק אותיות בעברית. "
        "אם מופיעות אותיות באנגלית, כדאי להחליף את שפת המקלדת."
    ),
    AnswerStatus.WRONG_LETTERS: (
        "עוד לא. צריך להשתמש בכל האותיות של המילה, וכל אות פעם אחת בלבד. "
        "אפשר לנסות שוב."
    ),
    AnswerStatus.SAME_AS_SOURCE: "זו המילה שבחידה. נסו לסדר את האותיות למילה אחרת.",
    AnswerStatus.UNKNOWN_WORD: (
        "האותיות נכונות, אבל המילה הזו לא מופיעה במאגר המילים. אפשר לנסות מילה אחרת."
    ),
}


@st.cache_resource(show_spinner="טוענים את מאגר המילים…")
def get_anagram_index() -> AnagramIndex:
    words = load_words(WORDS_FILE)
    index = build_anagram_index(words, MIN_WORD_LENGTH, MAX_WORD_LENGTH)
    if not index.keys:
        raise WordDatabaseError(
            "Word database has no words that form anagram puzzles", WORDS_FILE
        )
    logger.info(
        "Prepared %d puzzles from words of %d-%d letters",
        len(index.keys),
        MIN_WORD_LENGTH,
        MAX_WORD_LENGTH,
    )
    return index


def start_new_puzzle(index: AnagramIndex) -> None:
    seen_keys: set[str] = st.session_state.setdefault(SEEN_KEYS, set())
    previous: Puzzle | None = st.session_state.get(PUZZLE)
    if len(seen_keys) >= len(index.keys):
        seen_keys.clear()
        if previous is not None:
            seen_keys.add(previous.key)

    puzzle = create_puzzle(index, RNG, recent_keys=seen_keys)
    seen_keys.add(puzzle.key)
    st.session_state[PUZZLE] = puzzle
    st.session_state[FOUND_WORDS] = set()
    st.session_state[RESULT] = None
    st.session_state[HINT] = None
    st.session_state[SHOW_SOLUTION] = False
    st.session_state[ANSWER] = ""


def submit_answer() -> None:
    result = check_answer(st.session_state[PUZZLE], st.session_state[ANSWER])
    st.session_state[RESULT] = result
    if result.word is not None:
        st.session_state[FOUND_WORDS].add(result.word)
        st.session_state[HINT] = None


def reveal_hint() -> None:
    st.session_state[HINT] = choose_hint(
        st.session_state[PUZZLE], st.session_state[FOUND_WORDS]
    )
    st.session_state[RESULT] = None


def reveal_solution() -> None:
    st.session_state[SHOW_SOLUTION] = True
    st.session_state[RESULT] = None


def render_message(
    tone: MessageTone, text: str, words: Sequence[str] = (), note: str | None = None
) -> None:
    parts = [f'<p class="message-text">{html.escape(text)}</p>']
    if words:
        chips = "".join(
            f'<span class="word-chip">{html.escape(word)}</span>' for word in words
        )
        parts.append(f'<p class="message-words">{chips}</p>')
    if note:
        parts.append(f'<p class="message-note">{html.escape(note)}</p>')
    body = "".join(parts)
    st.html(
        f'<div class="message message-{tone}" role="status" dir="rtl" lang="he">'
        f"{body}</div>"
    )


def render_result(
    result: AnswerResult, puzzle: Puzzle, found_words: Collection[str]
) -> None:
    if result.status is AnswerStatus.CORRECT and result.word is not None:
        note = None
        if len(found_words) < len(puzzle.solutions):
            note = "יש עוד מילים אפשריות. אפשר להמשיך לחפש, או לעבור לחידה חדשה."
        render_message("success", "כל הכבוד! מצאתם מילה נכונה:", [result.word], note)
    else:
        render_message("gentle", GENTLE_FEEDBACK[result.status])


def render_puzzle(puzzle: Puzzle) -> None:
    st.html(
        '<div class="puzzle" dir="rtl" lang="he">'
        f'<h1 class="title">{html.escape(TITLE)}</h1>'
        f'<p class="instruction">{html.escape(INSTRUCTION)}</p>'
        f'<p class="source-word">{html.escape(puzzle.source)}</p>'
        "</div>"
    )


def load_index_or_stop() -> AnagramIndex:
    try:
        return get_anagram_index()
    except WordDatabaseError as error:
        logger.exception("The game cannot start without a usable word database")
        render_message(
            "error",
            "לא הצלחנו לטעון את מאגר המילים, ולכן אי אפשר להתחיל את המשחק.",
            note="יש לוודא שהקובץ data/words.txt קיים ותקין, ואז לרענן את הדף.",
        )
        st.code(str(error), language=None)
        st.stop()


def main() -> None:
    st.set_page_config(
        page_title=TITLE, layout="centered", initial_sidebar_state="collapsed"
    )
    st.html(f"<style>{STYLE_FILE.read_text(encoding='utf-8')}</style>")

    index = load_index_or_stop()
    if PUZZLE not in st.session_state:
        start_new_puzzle(index)
    puzzle: Puzzle = st.session_state[PUZZLE]

    render_puzzle(puzzle)

    with st.form("answer_form", border=False):
        st.text_input(
            "התשובה שלכם:", key=ANSWER, placeholder="כתבו כאן מילה", autocomplete="off"
        )
        st.form_submit_button(
            "בדיקה", type="primary", width="stretch", on_click=submit_answer
        )

    result: AnswerResult | None = st.session_state[RESULT]
    if result is not None:
        render_result(result, puzzle, st.session_state[FOUND_WORDS])

    hint_column, solution_column = st.columns(2)
    hint_column.button("רמז", width="stretch", on_click=reveal_hint)
    solution_column.button("הצגת פתרון", width="stretch", on_click=reveal_solution)

    if st.session_state[SHOW_SOLUTION]:
        label = "הפתרון:" if len(puzzle.solutions) == 1 else "כל הפתרונות:"
        render_message("info", label, puzzle.solutions)
    elif st.session_state[HINT] is not None:
        render_message("info", "רמז: אחת המילים האפשריות היא", [st.session_state[HINT]])

    st.button("חידה חדשה", width="stretch", on_click=start_new_puzzle, args=(index,))


main()
