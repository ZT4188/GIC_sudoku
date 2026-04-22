"""
SudokuDisplay: renders the board and status messages to stdout.

Separating display logic from game logic makes it straightforward to swap
out the UI (e.g. a graphical front-end) without touching the core engine.
"""

from sudoku_grid import EMPTY, GRID_SIZE, ROW_LABELS, SudokuGrid


class SudokuDisplay:
    """Renders Sudoku board state and messages to the console."""

    # ------------------------------------------------------------------
    # Grid rendering
    # ------------------------------------------------------------------

    def render_grid(self, grid: SudokuGrid) -> None:
        """Print the full 9×9 board with row/column labels."""
        cells = grid.get_cells()
        header = "    " + " ".join(str(c + 1) for c in range(GRID_SIZE))
        print(header)
        for r in range(GRID_SIZE):
            row_values = " ".join(
                str(cells[r][c]) if cells[r][c] != EMPTY else "_"
                for c in range(GRID_SIZE)
            )
            print(f"  {ROW_LABELS[r]} {row_values}")

    # ------------------------------------------------------------------
    # Structured messages
    # ------------------------------------------------------------------

    def show_welcome(self) -> None:
        print("Welcome to Sudoku!\n")

    def show_puzzle_header(self) -> None:
        print("\nHere is your puzzle:")

    def show_current_grid(self, grid: SudokuGrid) -> None:
        print("\nCurrent grid:")
        self.render_grid(grid)

    def show_move_accepted(self) -> None:
        print("\nMove accepted.")

    def show_cell_cleared(self) -> None:
        print("\nCell cleared.")

    def show_invalid_prefilled(self, cell_label: str) -> None:
        print(f"\nInvalid move. {cell_label} is pre-filled.")

    def show_hint(self, cell_label: str, value: int) -> None:
        print(f"Hint: Cell {cell_label} = {value}")

    def show_no_empty_cells(self) -> None:
        print("No empty cells remaining.")

    def show_validation(self, message: str) -> None:
        print(message)

    def show_completion(self) -> None:
        print("\nYou have successfully completed the Sudoku puzzle!")

    def show_goodbye(self) -> None:
        print("Thanks for playing!")

    def show_invalid_command(self, message: str) -> None:
        print(f"Invalid command: {message}")

    def prompt_command(self) -> None:
        print(
            "\nEnter command (e.g., A3 4, C5 clear, hint, check, quit):"
        )

    def prompt_play_again(self) -> str:
        return input("\nPress Enter to play again, or type 'q' to quit: ")
