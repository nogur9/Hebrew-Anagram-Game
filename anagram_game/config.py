"""Game settings: word database location and puzzle word lengths."""

from pathlib import Path
from typing import Final

PROJECT_ROOT: Final[Path] = Path(__file__).resolve().parent.parent
WORDS_FILE: Final[Path] = PROJECT_ROOT / "data" / "words.txt"

MIN_WORD_LENGTH: Final[int] = 3
MAX_WORD_LENGTH: Final[int] = 4
