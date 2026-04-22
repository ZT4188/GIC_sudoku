"""
Tests for PuzzleGenerator.

Verifies that generated puzzles satisfy structural and count requirements
without depending on a fixed random seed.
"""

import pytest

from puzzle_generator import PREFILLED_COUNT, PuzzleGenerator
from sudoku_grid import EMPTY, GRID_SIZE
from validator import SudokuValidator


@pytest.fixture
def generator():
    return PuzzleGenerator()


@pytest.fixture
def generated_grid(generator):
    return generator.generate()


# ---------------------------------------------------------------------------
# Grid structure
# ---------------------------------------------------------------------------

class TestGridStructure:
    def test_grid_is_9x9(self, generated_grid):
        cells = generated_grid.get_cells()
        assert len(cells) == GRID_SIZE
        assert all(len(row) == GRID_SIZE for row in cells)

    def test_all_values_in_valid_range(self, generated_grid):
        cells = generated_grid.get_cells()
        for row in cells:
            for v in row:
                assert 0 <= v <= 9


# ---------------------------------------------------------------------------
# Prefilled count
# ---------------------------------------------------------------------------

class TestPrefilledCount:
    def test_exactly_30_prefilled_cells(self, generated_grid):
        cells = generated_grid.get_cells()
        prefilled = sum(1 for r in range(GRID_SIZE) for c in range(GRID_SIZE)
                        if generated_grid.is_prefilled(r, c))
        assert prefilled == PREFILLED_COUNT

    def test_exactly_51_empty_cells(self, generated_grid):
        cells = generated_grid.get_cells()
        empty = sum(1 for row in cells for v in row if v == EMPTY)
        assert empty == GRID_SIZE * GRID_SIZE - PREFILLED_COUNT

    def test_prefilled_cells_are_non_zero(self, generated_grid):
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if generated_grid.is_prefilled(r, c):
                    assert generated_grid.get_value(r, c) != EMPTY


# ---------------------------------------------------------------------------
# Solution integrity
# ---------------------------------------------------------------------------

class TestSolutionIntegrity:
    def test_solution_is_complete_valid_sudoku(self, generated_grid):
        """The stored solution must satisfy all Sudoku constraints."""
        from sudoku_grid import SudokuGrid

        solution_cells = [
            [generated_grid.get_solution_value(r, c) for c in range(GRID_SIZE)]
            for r in range(GRID_SIZE)
        ]
        solution_grid = SudokuGrid(solution_cells)
        result = SudokuValidator().validate(solution_grid)
        assert result.is_valid is True

    def test_solution_contains_no_zeros(self, generated_grid):
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                assert generated_grid.get_solution_value(r, c) != EMPTY

    def test_prefilled_cells_match_solution(self, generated_grid):
        """Every given cell must equal the corresponding solution cell."""
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if generated_grid.is_prefilled(r, c):
                    assert generated_grid.get_value(r, c) == generated_grid.get_solution_value(r, c)


# ---------------------------------------------------------------------------
# Uniqueness / variety
# ---------------------------------------------------------------------------

class TestVariety:
    def test_two_generated_puzzles_are_different(self, generator):
        """Puzzles should not be identical (probabilistic, but overwhelmingly true)."""
        g1 = generator.generate().get_cells()
        g2 = generator.generate().get_cells()
        assert g1 != g2
