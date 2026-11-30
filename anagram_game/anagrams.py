"""Anagram logic: letter keys, the anagram index, puzzles, hints and answer checks."""

import random
from collections import defaultdict
from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass
from enum import Enum, auto
from types import MappingProxyType

from anagram_game.hebrew import (
    FINAL_LETTERS,
    clean_answer,
    contains_only_hebrew_letters,
    normalize_finals,
)


class AnswerStatus(Enum):
    CORRECT = auto()
    EMPTY = auto()
    NOT_HEBREW = auto()
    WRONG_LETTERS = auto()
    SAME_AS_SOURCE = auto()
    UNKNOWN_WORD = auto()


@dataclass(frozen=True, slots=True)
class AnswerResult:
    status: AnswerStatus
    word: str | None = None


@dataclass(frozen=True, slots=True)
class AnagramIndex:
    groups: Mapping[str, tuple[str, ...]]
    keys: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Puzzle:
    key: str
    source: str
    solutions: tuple[str, ...]


def anagram_key(word: str) -> str:
    return "".join(sorted(normalize_finals(word)))


def build_anagram_index(
    words: Iterable[str], min_length: int, max_length: int
) -> AnagramIndex:
    spellings_by_key: defaultdict[str, dict[str, str]] = defaultdict(dict)
    for word in (word for word in words if min_length <= len(word) <= max_length):
        spellings = spellings_by_key[anagram_key(word)]
        normalized = normalize_finals(word)
        # Spellings that differ only in a final letter (גיף / גיפ) are one word;
        # keep the standard spelling, which ends with the final form.
        if normalized not in spellings or word[-1] in FINAL_LETTERS:
            spellings[normalized] = word

    groups = {
        key: tuple(sorted(spellings.values()))
        for key, spellings in spellings_by_key.items()
        if len(spellings) > 1
    }
    return AnagramIndex(groups=MappingProxyType(groups), keys=tuple(sorted(groups)))


def find_anagrams(index: AnagramIndex, word: str) -> tuple[str, ...]:
    normalized = normalize_finals(word)
    group = index.groups.get(anagram_key(word), ())
    return tuple(
        candidate for candidate in group if normalize_finals(candidate) != normalized
    )


def create_puzzle(
    index: AnagramIndex, rng: random.Random, recent_keys: Collection[str] = ()
) -> Puzzle:
    if not index.keys:
        raise ValueError("The anagram index has no puzzles")
    fresh_keys = [key for key in index.keys if key not in recent_keys]
    key = rng.choice(fresh_keys or index.keys)
    source = rng.choice(index.groups[key])
    return Puzzle(key=key, source=source, solutions=find_anagrams(index, source))


def choose_hint(puzzle: Puzzle, found_words: Collection[str]) -> str:
    for word in puzzle.solutions:
        if word not in found_words:
            return word
    return puzzle.solutions[0]


def check_answer(puzzle: Puzzle, answer: str) -> AnswerResult:
    cleaned = clean_answer(answer)
    if not cleaned:
        return AnswerResult(AnswerStatus.EMPTY)
    if not contains_only_hebrew_letters(cleaned):
        return AnswerResult(AnswerStatus.NOT_HEBREW)
    if anagram_key(cleaned) != puzzle.key:
        return AnswerResult(AnswerStatus.WRONG_LETTERS)

    normalized = normalize_finals(cleaned)
    if normalized == normalize_finals(puzzle.source):
        return AnswerResult(AnswerStatus.SAME_AS_SOURCE)
    for solution in puzzle.solutions:
        if normalize_finals(solution) == normalized:
            return AnswerResult(AnswerStatus.CORRECT, word=solution)
    return AnswerResult(AnswerStatus.UNKNOWN_WORD)
