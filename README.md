# Hebrew-Anagram-Game

A calm Hebrew word game for older adults. The screen shows one Hebrew word, and the
player looks for another word made of exactly the same letters, each letter used once
(for example, צפע → פצע).

## Running the game

Requires Python 3.10 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate          # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The game opens in the browser at <http://localhost:8501>. Run `streamlit run` from the
project folder so the theme in `.streamlit/config.toml` (large text, calm colors, no
developer menu) is applied.

## How to play

- The word is shown in large letters under the instruction
  "מצאו מילה שאפשר להרכיב מכל האותיות".
- Type an answer and press **בדיקה** (or Enter). The answer must use every letter exactly
  once and be a word from the word list; the word shown in the puzzle does not count.
- A wrong answer gets a short, gentle explanation and can be corrected and checked again.
  There is no timer, score or penalty.
- **רמז** reveals one valid solution, **הצגת פתרון** shows all of them, and **חידה חדשה**
  moves to a new puzzle. A puzzle is not repeated in the same session until all puzzles
  have been shown.

## Word list

`data/words.txt` is a copy of `data/words.txt` from
[roni5604/hebrew-words-db](https://github.com/roni5604/hebrew-words-db) at commit
`879f0f4` (about 196,000 words, one per line, UTF-8). The word data is public domain
(CC0 1.0), so it can be bundled with the game. Because the file is local, the game works
offline and never downloads anything while playing.

The list is loaded and turned into anagram groups once per server process, and the result
is cached and shared by all players. While loading:

- Entries are skipped if they contain anything other than Hebrew letters, use a final
  letter in the middle of a word, or end with a regular כ, מ, נ or צ (these are acronyms
  that lost their gershayim, such as מעמ). A regular פ at the end is allowed, because
  loanwords use it (טיפ, קליפ).
- Puzzles use words of 3–4 letters (`MIN_WORD_LENGTH` and `MAX_WORD_LENGTH` in
  `anagram_game/config.py`). Longer words in this list are mostly inflected forms that are
  hard to recognise.
- Final letters count as their regular form when letters are compared
  (ך→כ, ם→מ, ן→נ, ף→פ, ץ→צ), but words are always displayed with correct spelling.
  For צפע, both פצע and עפץ are accepted, and an answer typed as עפצ is accepted and
  shown as עפץ.

If the file is missing or unreadable, the game shows a message instead of starting.
Restore the file and refresh the page. To update to the latest version of the list:

```bash
curl -fL -o data/words.txt https://raw.githubusercontent.com/roni5604/hebrew-words-db/main/data/words.txt
```

## Project structure

```text
app.py                   Streamlit interface: layout, buttons, messages, session state
style.css                right-to-left layout, large text, high-contrast colors
.streamlit/config.toml   Streamlit theme and minimal toolbar
anagram_game/
  config.py              word list path and puzzle word lengths
  hebrew.py              Hebrew letters, final-letter normalization, answer cleanup
  word_database.py       loading and validating the word list
  anagrams.py            anagram index, puzzle selection, hints, answer checks
data/words.txt           Hebrew word list (CC0, from hebrew-words-db)
```
