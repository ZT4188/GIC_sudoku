"""
PuzzleGenerator: produces a valid Sudoku puzzle backed by a unique solution.

Algorithm:
  1. Build a fully solved 9×9 grid via randomised backtracking.
  2. Randomly remove cells until exactly PREFILLED_COUNT givens remain.

The generator intentionally keeps things simple (it does not guarantee a
puzzle with a *unique* solution when solved by a human), but every generated
grid does have at least the stored solution.
"""

import random

from sudoku_grid import EMPTY, GRID_SIZE, SudokuGrid

PREFILLED_COUNT: int = 30


class PuzzleGenerator:
    """Generates a Sudoku puzzle with PREFILLED_COUNT pre-filled cells."""

    def generate(self) -> SudokuGrid:
        """
        Create and return a new SudokuGrid ready to play.

        The returned grid has:
          - Exactly PREFILLED_COUNT locked cells.
          - A complete solution stored for hint support.
        """
        solution = self._build_solution()
        puzzle = self._mask_cells(solution)
        grid = SudokuGrid(puzzle)
        grid.set_solution(solution)
        return grid

    # ------------------------------------------------------------------
    # Solution generation
    # ------------------------------------------------------------------

    def _build_solution(self) -> list[list[int]]:
        """Return a fully solved 9×9 grid using randomised backtracking."""
        grid: list[list[int]] = [[EMPTY] * GRID_SIZE for _ in range(GRID_SIZE)]
        self._backtrack(grid)
        return grid

    def _backtrack(self, grid: list[list[int]]) -> bool:
        """Fill *grid* in-place; return True when a solution is found."""
        empty = self._find_empty(grid)
        if empty is None:
            return True  # All cells filled – solution complete.
        row, col = empty
        candidates = list(range(1, 10))
        random.shuffle(candidates)  # Randomise for variety.
        for num in candidates:
            if self._is_valid_placement(grid, row, col, num):
                grid[row][col] = num
                if self._backtrack(grid):
                    return True
                grid[row][col] = EMPTY  # Undo on failure.
        return False

    def _find_empty(
        self, grid: list[list[int]]
    ) -> tuple[int, int] | None:
        """Return coordinates of the first empty cell, or None."""
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if grid[r][c] == EMPTY:
                    return (r, c)
        return None

    def _is_valid_placement(
        self, grid: list[list[int]], row: int, col: int, num: int
    ) -> bool:
        """Return True if placing *num* at (row, col) respects all constraints."""
        if num in grid[row]:
            return False
        if any(grid[r][col] == num for r in range(GRID_SIZE)):
            return False
        box_r, box_c = (row // 3) * 3, (col // 3) * 3
        for dr in range(3):
            for dc in range(3):
                if grid[box_r + dr][box_c + dc] == num:
                    return False
        return True

    # ------------------------------------------------------------------
    # Puzzle masking
    # ------------------------------------------------------------------

    def _mask_cells(self, solution: list[list[int]]) -> list[list[int]]:
        """Remove cells from *solution* until PREFILLED_COUNT remain."""
        total_cells = GRID_SIZE * GRID_SIZE
        cells_to_remove = total_cells - PREFILLED_COUNT

        all_positions = [
            (r, c) for r in range(GRID_SIZE) for c in range(GRID_SIZE)
        ]
        random.shuffle(all_positions)
        positions_to_remove = all_positions[:cells_to_remove]

        puzzle = [row[:] for row in solution]
        for r, c in positions_to_remove:
            puzzle[r][c] = EMPTY
        return puzzle
