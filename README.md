# Sudoku — Command-Line Game (Python)

A fully playable Sudoku game for the terminal, built with Python 3.12 and
developed using Test-Driven Development (TDD).

---

## Requirements

| Requirement | Version |
|-------------|---------|
| Python | 3.10 or later (uses `match`-free code, but uses `|` union types) |
| pytest | 7.0 or later (test runner only) |

No third-party runtime dependencies are required. `pytest` is used solely for
the test suite.

---

## Project layout

```
sudoku/
├── main.py                  # Entry point — run this to play
├── requirements.txt         # pytest (test dependency only)
├── pyproject.toml           # pytest configuration
├── README.md
├── src/
│   ├── sudoku_grid.py       # Core data model (SudokuGrid)
│   ├── validator.py         # Rule checker (SudokuValidator)
│   ├── puzzle_generator.py  # Backtracking puzzle builder (PuzzleGenerator)
│   ├── command_parser.py    # Input parser (CommandParser)
│   ├── display.py           # Console renderer (SudokuDisplay)
│   └── game.py              # Game loop controller (SudokuGame)
└── tests/
    ├── test_sudoku_grid.py
    ├── test_validator.py
    ├── test_puzzle_generator.py
    ├── test_command_parser.py
    └── test_game.py
```

---

## How to run

### 1. Clone / unzip the project

```bash
unzip sudoku.zip
cd sudoku
```

### 2. (Optional) Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
.venv\Scripts\activate.bat       # Windows
```

### 3. Install the test dependency

```bash
pip install -r requirements.txt
```

### 4. Play the game

```bash
python main.py
```

### 5. Run the test suite

```bash
python -m pytest tests/ -v
```

Expected output: **76 tests, all passing.**

---

## Supported commands

| Command | Example | Description |
|---------|---------|-------------|
| Place a number | `A3 4` | Put 4 in row A, column 3 |
| Clear a cell | `C5 clear` | Remove your entry from C5 |
| Get a hint | `hint` | Reveal one correct answer |
| Check the board | `check` | Report any rule violations |
| Quit | `quit` | End the game immediately |

---

## Design & architecture

### Core principles applied

**Single Responsibility Principle** — each class owns exactly one concern:

| Class | Responsibility |
|-------|---------------|
| `SudokuGrid` | Stores values; enforces pre-filled cell immutability |
| `SudokuValidator` | Checks row / column / subgrid constraints |
| `PuzzleGenerator` | Builds a solved board via backtracking, then masks cells |
| `CommandParser` | Translates raw text into `Command` value objects |
| `SudokuDisplay` | All console output lives here; no `print()` elsewhere |
| `SudokuGame` | Orchestrates the game loop; delegates everything else |

**Dependency Inversion** — `SudokuGame` receives all collaborators through
its constructor, making every component swappable and independently testable.

**Open/Closed** — adding a new command type requires only a new `CommandType`
enum variant, a parser branch, and a handler method; nothing else changes.

**Value objects** — `Command` and `ValidationResult` are frozen dataclasses,
preventing accidental mutation.

### Puzzle generation

1. A complete valid 9×9 grid is built using randomised backtracking (shuffle
   candidate digits before trying them, so every run produces a different board).
2. 51 randomly chosen cells are blanked, leaving exactly **30 pre-filled givens**
   as specified.
3. The full solution is retained inside the grid object and used to answer hint
   requests without running a solver again.

### Validation

The validator checks three constraint families in order — rows, columns, then
3×3 boxes — and returns on the first violation found, reporting the duplicated
value and the group name (e.g. `"Row A"`, `"Column 3"`, `"the same 3×3 subgrid"`).

### TDD approach

Tests were written *before* each implementation file.  The test files directly
mirror the spec's example scenarios:

* `test_sudoku_grid.py` — 18 unit tests covering cell access, immutability,
  completion detection, and solution storage.
* `test_validator.py` — 13 tests including the three violation examples from
  the spec (row, column, subgrid duplicates).
* `test_puzzle_generator.py` — 9 tests verifying structure, prefilled count,
  and solution integrity.
* `test_command_parser.py` — 25 tests covering every valid format and a full
  range of invalid inputs.
* `test_game.py` — 11 integration tests using mock generator and captured
  stdout to validate end-to-end behaviour without I/O.

---

## Environment

Compatible with **Windows**, **macOS**, and **Linux** (any system with
Python 3.10+). No OS-specific features are used.
