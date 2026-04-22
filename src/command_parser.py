"""
CommandParser: translates raw text input into structured Command objects.

Supported command formats
  ─────────────────────────────────────────────────────
  A3 4          Place number 4 in row A, column 3.
  C5 clear      Clear the user-entered value at C5.
  hint          Reveal the correct value for one empty cell.
  check         Validate the current board state.
  quit          End the game.
  ─────────────────────────────────────────────────────
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional

ROW_LABELS: str = "ABCDEFGHI"


class CommandType(Enum):
    PLACE = auto()
    CLEAR = auto()
    HINT = auto()
    CHECK = auto()
    QUIT = auto()
    INVALID = auto()


@dataclass(frozen=True)
class Command:
    """Immutable value object representing a parsed player action."""

    command_type: CommandType
    row: Optional[int] = None          # 0-indexed row
    col: Optional[int] = None          # 0-indexed column
    value: Optional[int] = None        # 1–9 for PLACE commands
    error_message: str = field(default="")


class CommandParser:
    """Parses a single line of user input into a Command."""

    def parse(self, raw: str) -> Command:
        """
        Parse *raw* text and return the corresponding Command.

        Returns a Command with CommandType.INVALID if the input cannot be
        understood, including a descriptive error_message.
        """
        tokens = raw.strip().split()
        if not tokens:
            return Command(CommandType.INVALID, error_message="Empty command.")

        keyword = tokens[0].upper()

        if keyword == "HINT":
            return Command(CommandType.HINT)
        if keyword == "CHECK":
            return Command(CommandType.CHECK)
        if keyword == "QUIT":
            return Command(CommandType.QUIT)

        if len(tokens) < 2:
            return Command(
                CommandType.INVALID,
                error_message=f"Unknown command '{raw.strip()}'. Expected a cell reference and action.",
            )

        cell = self._parse_cell(keyword)
        if cell is None:
            return Command(
                CommandType.INVALID,
                error_message=f"Invalid cell '{tokens[0]}'. Use a letter A–I and digit 1–9, e.g. A3.",
            )

        row, col = cell
        action = tokens[1].lower()

        if action == "clear":
            return Command(CommandType.CLEAR, row=row, col=col)

        if action.isdigit():
            value = int(action)
            if not 1 <= value <= 9:
                return Command(
                    CommandType.INVALID,
                    error_message="Number must be between 1 and 9.",
                )
            return Command(CommandType.PLACE, row=row, col=col, value=value)

        return Command(
            CommandType.INVALID,
            error_message=f"Invalid action '{tokens[1]}'. Expected a number 1–9 or 'clear'.",
        )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _parse_cell(self, cell_str: str) -> Optional[tuple[int, int]]:
        """
        Convert a cell string like 'A3' into zero-indexed (row, col).

        Returns None if *cell_str* is not a valid cell reference.
        """
        if len(cell_str) != 2:
            return None
        row_char, col_char = cell_str[0], cell_str[1]
        if row_char not in ROW_LABELS:
            return None
        if not col_char.isdigit() or not (1 <= int(col_char) <= 9):
            return None
        return ROW_LABELS.index(row_char), int(col_char) - 1
