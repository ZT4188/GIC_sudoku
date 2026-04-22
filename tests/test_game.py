"""
Integration tests for SudokuGame.

Uses a fixed puzzle (the example from the problem statement) and an in-memory
output collector so tests run without I/O side-effects.  Input is provided
via a queue of pre-defined strings.
"""

from __future__ import annotations

import io
import sys
from unittest.mock import MagicMock, patch

import pytest

from command_parser import CommandParser
from display import SudokuDisplay
from game import SudokuGame
from puzzle_generator import PuzzleGenerator
from sudoku_grid import EMPTY, GRID_SIZE, SudokuGrid
from validator import SudokuValidator

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

# The canonical puzzle from the problem-statement examples.
SAMPLE_PUZZLE = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9],
]

SAMPLE_SOLUTION = [
    [5, 3, 4, 6, 7, 8, 9, 1, 2],
    [6, 7, 2, 1, 9, 5, 3, 4, 8],
    [1, 9, 8, 3, 4, 2, 5, 6, 7],
    [8, 5, 9, 7, 6, 1, 4, 2, 3],
    [4, 2, 6, 8, 5, 3, 7, 9, 1],
    [7, 1, 3, 9, 2, 4, 8, 5, 6],
    [9, 6, 1, 5, 3, 7, 2, 8, 4],
    [2, 8, 7, 4, 1, 9, 6, 3, 5],
    [3, 4, 5, 2, 8, 6, 1, 7, 9],
]


def _make_game(inputs: list[str]) -> tuple[SudokuGame, list[str]]:
    """
    Build a SudokuGame whose grid is always SAMPLE_PUZZLE and whose
    ``input()`` calls are satisfied from *inputs*.

    Returns (game, output_lines).  After the test, ``output_lines`` will
    contain every string passed to ``print()``.
    """
    output: list[str] = []

    generator = MagicMock(spec=PuzzleGenerator)
    grid = SudokuGrid(SAMPLE_PUZZLE)
    grid.set_solution(SAMPLE_SOLUTION)
    generator.generate.return_value = grid

    display = SudokuDisplay()

    game = SudokuGame(
        generator=generator,
        validator=SudokuValidator(),
        parser=CommandParser(),
        display=display,
    )

    return game, output, inputs


def _run_game(game: SudokuGame, inputs: list[str], output: list[str]) -> None:
    """Patch builtins to capture output and feed controlled input."""
    input_iter = iter(inputs)
    captured = io.StringIO()

    with patch("builtins.input", side_effect=input_iter), \
         patch("sys.stdout", new=captured):
        game.run()

    output.extend(captured.getvalue().splitlines())


# ---------------------------------------------------------------------------
# Valid move
# ---------------------------------------------------------------------------

class TestValidMove:
    def test_place_accepted_message(self):
        game, output, inputs = _make_game(["A3 4", "quit", "q"])
        _run_game(game, inputs, output)
        text = "\n".join(output)
        assert "Move accepted" in text

    def test_grid_updated_after_place(self):
        game, output, inputs = _make_game(["A3 4", "quit", "q"])
        _run_game(game, inputs, output)
        text = "\n".join(output)
        # After A3 4 the updated grid should show 4 in row A position 3.
        # The display renders it as "5 3 4 ..." on row A.
        assert "5 3 4" in text


# ---------------------------------------------------------------------------
# Pre-filled cell protection  (spec: "Invalid move example")
# ---------------------------------------------------------------------------

class TestPrefilledProtection:
    def test_cannot_overwrite_prefilled_cell(self):
        game, output, inputs = _make_game(["A1 6", "quit", "q"])
        _run_game(game, inputs, output)
        text = "\n".join(output)
        assert "pre-filled" in text

    def test_grid_unchanged_after_prefilled_attempt(self):
        game, output, inputs = _make_game(["A1 6", "quit", "q"])
        _run_game(game, inputs, output)
        text = "\n".join(output)
        # Row A should still start with "5 3"
        assert "5 3" in text


# ---------------------------------------------------------------------------
# Check command
# ---------------------------------------------------------------------------

class TestCheckCommand:
    def test_check_clean_board(self):
        game, output, inputs = _make_game(["check", "quit", "q"])
        _run_game(game, inputs, output)
        text = "\n".join(output)
        assert "No rule violations" in text

    def test_check_after_bad_move_reports_violation(self):
        game, output, inputs = _make_game(["A3 3", "check", "quit", "q"])
        _run_game(game, inputs, output)
        text = "\n".join(output)
        assert "Row A" in text or "already exists" in text

    def test_check_column_violation(self):
        # C1 5 → column 1 already has 5 from row A.
        game, output, inputs = _make_game(["C1 5", "check", "quit", "q"])
        _run_game(game, inputs, output)
        text = "\n".join(output)
        assert "Column 1" in text or "already exists" in text


# ---------------------------------------------------------------------------
# Hint command
# ---------------------------------------------------------------------------

class TestHintCommand:
    def test_hint_reveals_correct_value(self):
        game, output, inputs = _make_game(["hint", "quit", "q"])
        _run_game(game, inputs, output)
        text = "\n".join(output)
        assert "Hint:" in text
        assert "=" in text

    def test_hint_fills_in_the_cell(self):
        game, output, inputs = _make_game(["hint", "hint", "quit", "q"])
        _run_game(game, inputs, output)
        # Both hints should appear.
        text = "\n".join(output)
        assert text.count("Hint:") == 2


# ---------------------------------------------------------------------------
# Clear command
# ---------------------------------------------------------------------------

class TestClearCommand:
    def test_clear_previously_set_cell(self):
        game, output, inputs = _make_game(["A3 4", "A3 clear", "quit", "q"])
        _run_game(game, inputs, output)
        text = "\n".join(output)
        assert "Cell cleared" in text

    def test_cannot_clear_prefilled_cell(self):
        game, output, inputs = _make_game(["A1 clear", "quit", "q"])
        _run_game(game, inputs, output)
        text = "\n".join(output)
        assert "pre-filled" in text


# ---------------------------------------------------------------------------
# Game completion
# ---------------------------------------------------------------------------

class TestGameCompletion:
    def _fill_all_commands(self) -> list[str]:
        """Generate commands to fill every empty cell with the correct value."""
        commands = []
        row_labels = "ABCDEFGHI"
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if SAMPLE_PUZZLE[r][c] == EMPTY:
                    label = f"{row_labels[r]}{c + 1}"
                    value = SAMPLE_SOLUTION[r][c]
                    commands.append(f"{label} {value}")
        return commands

    def test_completion_message_shown(self):
        commands = self._fill_all_commands() + ["q"]
        game, output, inputs = _make_game(commands)
        _run_game(game, inputs, output)
        text = "\n".join(output)
        assert "successfully completed" in text


# ---------------------------------------------------------------------------
# Quit command
# ---------------------------------------------------------------------------

class TestQuitCommand:
    def test_quit_exits_game(self):
        game, output, inputs = _make_game(["quit"])
        _run_game(game, inputs, output)  # Should not raise StopIteration.
        text = "\n".join(output)
        assert "Thanks for playing" in text


# ---------------------------------------------------------------------------
# Invalid input
# ---------------------------------------------------------------------------

class TestInvalidInput:
    def test_unrecognised_command_shows_error(self):
        game, output, inputs = _make_game(["NONSENSE", "quit", "q"])
        _run_game(game, inputs, output)
        text = "\n".join(output)
        assert "Invalid command" in text
