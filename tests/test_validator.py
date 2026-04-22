"""
Tests for SudokuValidator.

Covers row, column, and 3×3 subgrid duplicate detection as well as the
happy-path (no violations).
"""

import pytest

from sudoku_grid import EMPTY, GRID_SIZE, SudokuGrid
from validator import SudokuValidator

# ---------------------------------------------------------------------------
# Known-good puzzle from the problem statement (starting position)
# ---------------------------------------------------------------------------

VALID_PUZZLE = [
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

COMPLETE_SOLUTION = [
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


@pytest.fixture
def validator():
    return SudokuValidator()


def _grid_from(cells):
    return SudokuGrid(cells)


# ---------------------------------------------------------------------------
# Valid states
# ---------------------------------------------------------------------------

class TestValidStates:
    def test_empty_grid_is_valid(self, validator):
        grid = _grid_from([[EMPTY] * GRID_SIZE for _ in range(GRID_SIZE)])
        result = validator.validate(grid)
        assert result.is_valid is True

    def test_partial_valid_puzzle_is_valid(self, validator):
        grid = _grid_from(VALID_PUZZLE)
        result = validator.validate(grid)
        assert result.is_valid is True

    def test_complete_solution_is_valid(self, validator):
        grid = _grid_from(COMPLETE_SOLUTION)
        result = validator.validate(grid)
        assert result.is_valid is True

    def test_success_message_content(self, validator):
        grid = _grid_from([[EMPTY] * GRID_SIZE for _ in range(GRID_SIZE)])
        result = validator.validate(grid)
        assert "No rule violations" in result.message


# ---------------------------------------------------------------------------
# Row violations  (maps to "Violation example" in the spec)
# ---------------------------------------------------------------------------

class TestRowViolation:
    def test_duplicate_in_row_a(self, validator):
        cells = [row[:] for row in VALID_PUZZLE]
        cells[0][2] = 3  # Row A already has a 3.
        grid = _grid_from(cells)
        result = validator.validate(grid)
        assert result.is_valid is False
        assert "3" in result.message
        assert "Row A" in result.message

    def test_duplicate_in_row_i(self, validator):
        cells = [row[:] for row in VALID_PUZZLE]
        cells[8][0] = 7  # Row I already has a 7 at col 8.
        grid = _grid_from(cells)
        result = validator.validate(grid)
        assert result.is_valid is False
        assert "Row I" in result.message


# ---------------------------------------------------------------------------
# Column violations  (maps to "Violation example 2" in the spec)
# ---------------------------------------------------------------------------

class TestColumnViolation:
    def test_duplicate_in_column_1(self, validator):
        cells = [row[:] for row in VALID_PUZZLE]
        cells[2][0] = 5  # Column 1 already has 5 at row A.
        grid = _grid_from(cells)
        result = validator.validate(grid)
        assert result.is_valid is False
        assert "5" in result.message
        assert "Column 1" in result.message

    def test_duplicate_in_column_9(self, validator):
        # Column 9 already contains 6 (row F, index 5).
        # Row A does not contain 6, so the row check passes first.
        cells = [row[:] for row in VALID_PUZZLE]
        cells[0][8] = 6
        grid = _grid_from(cells)
        result = validator.validate(grid)
        assert result.is_valid is False
        assert "Column 9" in result.message


# ---------------------------------------------------------------------------
# Subgrid violations  (maps to "Violation example 3" in the spec)
# ---------------------------------------------------------------------------

class TestSubgridViolation:
    def test_duplicate_in_top_left_subgrid(self, validator):
        # Place 5 at B2 — top-left box already has 5 at A1.
        # Row B and column 2 do not contain 5, so subgrid fires first.
        cells = [row[:] for row in VALID_PUZZLE]
        # B2=8: top-left box has 8 (C3), row B and col 2 don't have 8.
        cells[1][1] = 8
        grid = _grid_from(cells)
        result = validator.validate(grid)
        assert result.is_valid is False
        assert "3×3 subgrid" in result.message
        assert "8" in result.message

    def test_duplicate_in_bottom_right_subgrid(self, validator):
        # Place 7 at H7 — bottom-right box already has 7 at I8.
        # Row H and column 7 do not contain 7, so subgrid fires first.
        cells = [row[:] for row in VALID_PUZZLE]
        cells[7][6] = 7
        grid = _grid_from(cells)
        result = validator.validate(grid)
        assert result.is_valid is False
        assert "3×3 subgrid" in result.message


# ---------------------------------------------------------------------------
# ValidationResult is immutable
# ---------------------------------------------------------------------------

class TestValidationResult:
    def test_result_is_frozen(self, validator):
        grid = _grid_from([[EMPTY] * GRID_SIZE for _ in range(GRID_SIZE)])
        result = validator.validate(grid)
        with pytest.raises((AttributeError, TypeError)):
            result.is_valid = False  # type: ignore[misc]
