"""
SudokuGrid: core data model representing a Sudoku board.

Responsibilities:
  - Store cell values (user-entered and pre-filled).
  - Enforce immutability of pre-filled cells.
  - Track the authoritative solution for hint support.
"""

from typing import Optional

EMPTY: int = 0
GRID_SIZE: int = 9
ROW_LABELS: str = "ABCDEFGHI"


class CellNotModifiableError(Exception):
    """Raised when the user attempts to modify a pre-filled cell."""


class SudokuGrid:
    """A 9×9 Sudoku board with an associated complete solution."""

    def __init__(self, prefilled: list[list[int]]) -> None:
        """
        Initialise the grid.

        Args:
            prefilled: A 9×9 list-of-lists where non-zero values are the
                       puzzle's given (locked) cells and 0 means empty.
        """
        self._prefilled_mask: list[list[bool]] = [
            [v != EMPTY for v in row] for row in prefilled
        ]
        self._cells: list[list[int]] = [row[:] for row in prefilled]
        self._solution: list[list[int]] = []

    # ------------------------------------------------------------------
    # Solution management
    # ------------------------------------------------------------------

    def set_solution(self, solution: list[list[int]]) -> None:
        """Store the complete, correct solution (used for hints)."""
        self._solution = [row[:] for row in solution]

    def get_solution_value(self, row: int, col: int) -> int:
        """Return the correct value for the given cell from the solution."""
        return self._solution[row][col]

    # ------------------------------------------------------------------
    # Cell access
    # ------------------------------------------------------------------

    def get_value(self, row: int, col: int) -> int:
        """Return the current value at (row, col); 0 means empty."""
        return self._cells[row][col]

    def is_prefilled(self, row: int, col: int) -> bool:
        """Return True if (row, col) was given as part of the puzzle."""
        return self._prefilled_mask[row][col]

    def set_value(self, row: int, col: int, value: int) -> None:
        """
        Place *value* at (row, col).

        Raises:
            CellNotModifiableError: if the cell is pre-filled.
        """
        if self.is_prefilled(row, col):
            cell_label = f"{ROW_LABELS[row]}{col + 1}"
            raise CellNotModifiableError(
                f"Invalid move. {cell_label} is pre-filled."
            )
        self._cells[row][col] = value

    def clear_value(self, row: int, col: int) -> None:
        """
        Reset (row, col) to EMPTY.

        Raises:
            CellNotModifiableError: if the cell is pre-filled.
        """
        if self.is_prefilled(row, col):
            cell_label = f"{ROW_LABELS[row]}{col + 1}"
            raise CellNotModifiableError(
                f"Invalid move. {cell_label} is pre-filled."
            )
        self._cells[row][col] = EMPTY

    # ------------------------------------------------------------------
    # Board state queries
    # ------------------------------------------------------------------

    def get_cells(self) -> list[list[int]]:
        """Return a deep copy of the current cell grid."""
        return [row[:] for row in self._cells]

    def is_complete(self) -> bool:
        """Return True when every cell has a non-zero value."""
        return all(
            self._cells[r][c] != EMPTY
            for r in range(GRID_SIZE)
            for c in range(GRID_SIZE)
        )

    def find_empty_cell(self) -> Optional[tuple[int, int]]:
        """Return (row, col) of the first empty cell, or None if full."""
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if self._cells[r][c] == EMPTY:
                    return (r, c)
        return None
