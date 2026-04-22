"""
SudokuValidator: verifies that the current board state violates no Sudoku rules.

Checks:
  - Each row contains no duplicates.
  - Each column contains no duplicates.
  - Each 3×3 sub-grid contains no duplicates.

Empty cells (value == 0) are ignored during validation.
"""

from dataclasses import dataclass

from sudoku_grid import EMPTY, GRID_SIZE, SudokuGrid


@dataclass(frozen=True)
class ValidationResult:
    """Immutable result returned by SudokuValidator.validate()."""

    is_valid: bool
    message: str


class SudokuValidator:
    """Validates a SudokuGrid against standard Sudoku rules."""

    def validate(self, grid: SudokuGrid) -> ValidationResult:
        """
        Run all constraint checks on *grid*.

        Returns:
            ValidationResult with is_valid=True and a success message,
            or is_valid=False with a descriptive violation message.
        """
        cells = grid.get_cells()

        for r in range(GRID_SIZE):
            result = self._check_group(cells[r], f"Row {chr(ord('A') + r)}")
            if not result.is_valid:
                return result

        for c in range(GRID_SIZE):
            column = [cells[r][c] for r in range(GRID_SIZE)]
            result = self._check_group(column, f"Column {c + 1}")
            if not result.is_valid:
                return result

        for box_r in range(3):
            for box_c in range(3):
                subgrid = [
                    cells[box_r * 3 + dr][box_c * 3 + dc]
                    for dr in range(3)
                    for dc in range(3)
                ]
                result = self._check_group(subgrid, "the same 3×3 subgrid")
                if not result.is_valid:
                    return result

        return ValidationResult(is_valid=True, message="No rule violations detected.")

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _check_group(self, group: list[int], group_name: str) -> ValidationResult:
        """Return a failure result if *group* contains a duplicate non-zero value."""
        seen: set[int] = set()
        for value in group:
            if value == EMPTY:
                continue
            if value in seen:
                return ValidationResult(
                    is_valid=False,
                    message=f"Number {value} already exists in {group_name}.",
                )
            seen.add(value)
        return ValidationResult(is_valid=True, message="")
