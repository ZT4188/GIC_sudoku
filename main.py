"""
main.py – entry point for the command-line Sudoku game.

Run with:
    python main.py
"""

import sys
import os

# Allow running from the project root without installing the package.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from command_parser import CommandParser
from display import SudokuDisplay
from game import SudokuGame
from puzzle_generator import PuzzleGenerator
from validator import SudokuValidator


def main() -> None:
    game = SudokuGame(
        generator=PuzzleGenerator(),
        validator=SudokuValidator(),
        parser=CommandParser(),
        display=SudokuDisplay(),
    )
    game.run()


if __name__ == "__main__":
    main()
