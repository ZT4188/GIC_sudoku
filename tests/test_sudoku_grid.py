"""
Tests for SudokuGrid.

Follows TDD: each test was written to drive the implementation of a specific
behaviour in sudoku_grid.py.
"""

import pytest

from sudoku_grid import EMPTY, GRID_SIZE, CellNotModifiableError, SudokuGrid

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_empty_grid() -> SudokuGrid:
    return SudokuGrid([[EMPTY] * GRID_SIZE for _ in range(GRID_SIZE)])


def _make_grid_with_prefilled() -> SudokuGrid:
    """Returns a grid whose top-left cell (0,0) is pre-filled with 5."""
    cells = [[EMPTY] * GRID_SIZE for _ in range(GRID_SIZE)]
    cells[0][0] = 5
    return SudokuGrid(cells)


# ---------------------------------------------------------------------------
# Initialisation
# ---------------------------------------------------------------------------

class TestSudokuGridInit:
    def test_empty_grid_has_all_zeros(self):
        grid = _make_empty_grid()
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                assert grid.get_value(r, c) == EMPTY

    def test_prefilled_cell_reports_correct_value(self):
        grid = _make_grid_with_prefilled()
        assert grid.get_value(0, 0) == 5

    def test_prefilled_cell_is_marked_as_prefilled(self):
        grid = _make_grid_with_prefilled()
        assert grid.is_prefilled(0, 0) is True

    def test_empty_cell_is_not_prefilled(self):
        grid = _make_grid_with_prefilled()
        assert grid.is_prefilled(0, 1) is False


# ---------------------------------------------------------------------------
# set_value / clear_value
# ---------------------------------------------------------------------------

class TestSetValue:
    def test_set_value_on_empty_cell(self):
        grid = _make_empty_grid()
        grid.set_value(4, 4, 7)
        assert grid.get_value(4, 4) == 7

    def test_set_value_on_prefilled_cell_raises(self):
        grid = _make_grid_with_prefilled()
        with pytest.raises(CellNotModifiableError):
            grid.set_value(0, 0, 3)

    def test_error_message_contains_cell_label(self):
        grid = _make_grid_with_prefilled()
        with pytest.raises(CellNotModifiableError, match="A1"):
            grid.set_value(0, 0, 3)


class TestClearValue:
    def test_clear_empty_cell_remains_empty(self):
        grid = _make_empty_grid()
        grid.set_value(1, 1, 4)
        grid.clear_value(1, 1)
        assert grid.get_value(1, 1) == EMPTY

    def test_clear_prefilled_cell_raises(self):
        grid = _make_grid_with_prefilled()
        with pytest.raises(CellNotModifiableError):
            grid.clear_value(0, 0)


# ---------------------------------------------------------------------------
# is_complete
# ---------------------------------------------------------------------------

class TestIsComplete:
    def test_empty_grid_is_not_complete(self):
        grid = _make_empty_grid()
        assert grid.is_complete() is False

    def test_partially_filled_grid_is_not_complete(self):
        grid = _make_empty_grid()
        grid.set_value(0, 0, 1)
        assert grid.is_complete() is False

    def test_fully_filled_grid_is_complete(self):
        cells = [[((r * GRID_SIZE + c) % 9 + 1) for c in range(GRID_SIZE)] for r in range(GRID_SIZE)]
        grid = SudokuGrid(cells)
        assert grid.is_complete() is True


# ---------------------------------------------------------------------------
# find_empty_cell
# ---------------------------------------------------------------------------

class TestFindEmptyCell:
    def test_returns_none_when_no_empty_cells(self):
        cells = [[(c % 9 + 1) for c in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        grid = SudokuGrid(cells)
        assert grid.find_empty_cell() is None

    def test_returns_first_empty_cell(self):
        grid = _make_empty_grid()
        assert grid.find_empty_cell() == (0, 0)

    def test_skips_prefilled_cells(self):
        cells = [[EMPTY] * GRID_SIZE for _ in range(GRID_SIZE)]
        cells[0][0] = 9  # prefilled
        grid = SudokuGrid(cells)
        assert grid.find_empty_cell() == (0, 1)


# ---------------------------------------------------------------------------
# get_cells returns a deep copy
# ---------------------------------------------------------------------------

class TestGetCells:
    def test_returns_copy_not_reference(self):
        grid = _make_empty_grid()
        copy = grid.get_cells()
        copy[0][0] = 99
        assert grid.get_value(0, 0) == EMPTY  # Original unchanged.


# ---------------------------------------------------------------------------
# Solution / hints
# ---------------------------------------------------------------------------

class TestSolution:
    def test_get_solution_value(self):
        grid = _make_empty_grid()
        solution = [[i + 1 for i in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        grid.set_solution(solution)
        assert grid.get_solution_value(0, 3) == 4
        assert grid.get_solution_value(8, 8) == 9
