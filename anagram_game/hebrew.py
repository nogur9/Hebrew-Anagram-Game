"""Hebrew text helpers: letter checks, final-letter normalization, answer cleanup."""

import unicodedata
from typing import Final

FINAL_TO_REGULAR: Final[dict[str, str]] = {
    "ך": "כ",
    "ם": "מ",
    "ן": "נ",
    "ף": "פ",
    "ץ": "צ",
}
FINAL_LETTERS: Final[frozenset[str]] = frozenset(FINAL_TO_REGULAR)
HEBREW_LETTERS: Final[frozenset[str]] = (
    frozenset("אבגדהוזחטיכלמנסעפצקרשת") | FINAL_LETTERS
)

# Standard spelling requires the final form of these letters at the end of a word.
# A regular פ is allowed there because loanwords use it for a "p" sound (טיפ, קליפ).
LETTERS_REQUIRING_FINAL_FORM: Final[frozenset[str]] = frozenset("כמנצ")

_FINALS_TABLE: Final[dict[int, str]] = str.maketrans(FINAL_TO_REGULAR)
_IGNORED_ANSWER_CHARACTERS: Final[frozenset[str]] = frozenset("'\"`׳״‘’“”")
_IGNORED_UNICODE_CATEGORIES: Final[frozenset[str]] = frozenset({"Mn", "Cf"})


def normalize_finals(word: str) -> str:
    return word.translate(_FINALS_TABLE)


def contains_only_hebrew_letters(text: str) -> bool:
    return bool(text) and all(char in HEBREW_LETTERS for char in text)


def is_valid_hebrew_word(word: str) -> bool:
    if not contains_only_hebrew_letters(word):
        return False
    if any(char in FINAL_LETTERS for char in word[:-1]):
        return False
    return word[-1] not in LETTERS_REQUIRING_FINAL_FORM


def clean_answer(text: str) -> str:
    # NFKD splits pointed letters (such as U+FB2A "שׁ") into a base letter plus
    # combining marks, so niqqud is dropped with the other Mn marks. Cf covers
    # invisible direction marks.
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(
        char
        for char in decomposed
        if not char.isspace()
        and char not in _IGNORED_ANSWER_CHARACTERS
        and unicodedata.category(char) not in _IGNORED_UNICODE_CATEGORIES
    )
