"""
SudokuGame: top-level controller that drives the game loop.

Responsibilities:
  - Coordinate puzzle generation, input parsing, validation, and display.
  - Delegate each concern to a dedicated collaborator (SRP / DI).
  - Support repeated play without restarting the process.
"""

from command_parser import Command, CommandParser, CommandType
from display import SudokuDisplay
from puzzle_generator import PuzzleGenerator
from sudoku_grid import ROW_LABELS, CellNotModifiableError, SudokuGrid
from validator import SudokuValidator


class SudokuGame:
    """
    Orchestrates a full Sudoku session.

    All collaborators are injected via the constructor, enabling easy
    substitution in tests (Dependency Inversion Principle).
    """

    def __init__(
        self,
        generator: PuzzleGenerator,
        validator: SudokuValidator,
        parser: CommandParser,
        display: SudokuDisplay,
    ) -> None:
        self._generator = generator
        self._validator = validator
        self._parser = parser
        self._display = display
        self._grid: SudokuGrid | None = None

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def run(self) -> None:
        """Start the outer session loop (welcome → play → play-again)."""
        self._display.show_welcome()
        while True:
            self._grid = self._generator.generate()
            self._display.show_puzzle_header()
            self._display.render_grid(self._grid)
            quit_requested = self._play_round()
            if quit_requested:
                self._display.show_goodbye()
                break
            again = self._display.prompt_play_again()
            if again.strip().lower() == "q":
                self._display.show_goodbye()
                break

    # ------------------------------------------------------------------
    # Round loop
    # ------------------------------------------------------------------

    def _play_round(self) -> bool:
        """
        Run one puzzle until completion or the user quits.

        Returns:
            True  – the user typed 'quit' (exit the whole session).
            False – the puzzle was completed (offer play-again).
        """
        while True:
            self._display.prompt_command()
            raw = input()
            command = self._parser.parse(raw)
            result = self._dispatch(command)
            if result == "quit":
                return True
            if result == "complete":
                return False

    def _dispatch(self, command: Command) -> str | None:
        """
        Execute *command* and return a sentinel string when the loop
        should end ('quit' or 'complete'), or None to keep playing.
        """
        if command.command_type == CommandType.QUIT:
            return "quit"

        if command.command_type == CommandType.CHECK:
            self._handle_check()

        elif command.command_type == CommandType.HINT:
            self._handle_hint()

        elif command.command_type == CommandType.PLACE:
            if self._handle_place(command):
                return "complete"

        elif command.command_type == CommandType.CLEAR:
            self._handle_clear(command)

        else:  # INVALID
            self._display.show_invalid_command(command.error_message)

        return None

    # ------------------------------------------------------------------
    # Command handlers
    # ------------------------------------------------------------------

    def _handle_check(self) -> None:
        result = self._validator.validate(self._grid)
        self._display.show_validation(result.message)

    def _handle_hint(self) -> None:
        empty = self._grid.find_empty_cell()
        if empty is None:
            self._display.show_no_empty_cells()
            return
        row, col = empty
        value = self._grid.get_solution_value(row, col)
        cell_label = f"{ROW_LABELS[row]}{col + 1}"
        self._display.show_hint(cell_label, value)
        self._grid.set_value(row, col, value)
        self._display.show_current_grid(self._grid)

    def _handle_place(self, command: Command) -> bool:
        """
        Attempt to place a number.

        Returns:
            True if the puzzle is now complete and correct.
        """
        cell_label = f"{ROW_LABELS[command.row]}{command.col + 1}"
        try:
            self._grid.set_value(command.row, command.col, command.value)
        except CellNotModifiableError:
            self._display.show_invalid_prefilled(cell_label)
            self._display.show_current_grid(self._grid)
            return False

        self._display.show_move_accepted()
        self._display.show_current_grid(self._grid)

        if self._grid.is_complete():
            validation = self._validator.validate(self._grid)
            if validation.is_valid:
                self._display.show_completion()
                return True
            # Puzzle is full but contains errors — inform the user.
            self._display.show_validation(validation.message)

        return False

    def _handle_clear(self, command: Command) -> None:
        cell_label = f"{ROW_LABELS[command.row]}{command.col + 1}"
        try:
            self._grid.clear_value(command.row, command.col)
        except CellNotModifiableError:
            self._display.show_invalid_prefilled(cell_label)
            self._display.show_current_grid(self._grid)
            return
        self._display.show_cell_cleared()
        self._display.show_current_grid(self._grid)
