"""Loading and validation of the Hebrew word list file (UTF-8, one word per line)."""

import logging
from pathlib import Path

from anagram_game.hebrew import is_valid_hebrew_word

logger = logging.getLogger(__name__)


class WordDatabaseError(Exception):
    def __init__(self, reason: str, path: Path) -> None:
        super().__init__(f"{reason}: {path}")
        self.reason: str = reason
        self.path: Path = path


def load_words(path: Path) -> frozenset[str]:
    try:
        text = path.read_text(encoding="utf-8-sig")
    except FileNotFoundError as error:
        raise WordDatabaseError("Word database file not found", path) from error
    except UnicodeDecodeError as error:
        raise WordDatabaseError("Word database file is not UTF-8 text", path) from error
    except OSError as error:
        raise WordDatabaseError("Word database file cannot be read", path) from error

    words: set[str] = set()
    invalid_entries = 0
    for line in text.splitlines():
        entry = line.strip()
        if not entry:
            continue
        if is_valid_hebrew_word(entry):
            words.add(entry)
        else:
            invalid_entries += 1

    if not words:
        raise WordDatabaseError(
            "Word database file contains no valid Hebrew words", path
        )

    logger.info(
        "Loaded %d words from %s (%d invalid entries skipped)",
        len(words),
        path,
        invalid_entries,
    )
    return frozenset(words)
