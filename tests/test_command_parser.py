"""
Tests for CommandParser.

Covers every supported command format and a range of invalid inputs.
"""

import pytest

from command_parser import Command, CommandParser, CommandType


@pytest.fixture
def parser():
    return CommandParser()


# ---------------------------------------------------------------------------
# Single-keyword commands
# ---------------------------------------------------------------------------

class TestKeywordCommands:
    def test_hint_lowercase(self, parser):
        cmd = parser.parse("hint")
        assert cmd.command_type == CommandType.HINT

    def test_hint_uppercase(self, parser):
        cmd = parser.parse("HINT")
        assert cmd.command_type == CommandType.HINT

    def test_hint_mixed_case(self, parser):
        cmd = parser.parse("Hint")
        assert cmd.command_type == CommandType.HINT

    def test_check_command(self, parser):
        cmd = parser.parse("check")
        assert cmd.command_type == CommandType.CHECK

    def test_quit_command(self, parser):
        cmd = parser.parse("quit")
        assert cmd.command_type == CommandType.QUIT

    def test_hint_has_no_row_col(self, parser):
        cmd = parser.parse("hint")
        assert cmd.row is None
        assert cmd.col is None


# ---------------------------------------------------------------------------
# PLACE commands
# ---------------------------------------------------------------------------

class TestPlaceCommands:
    def test_place_a1_value_4(self, parser):
        cmd = parser.parse("A1 4")
        assert cmd.command_type == CommandType.PLACE
        assert cmd.row == 0
        assert cmd.col == 0
        assert cmd.value == 4

    def test_place_b3_7(self, parser):
        cmd = parser.parse("B3 7")
        assert cmd.command_type == CommandType.PLACE
        assert cmd.row == 1
        assert cmd.col == 2
        assert cmd.value == 7

    def test_place_i9_9(self, parser):
        cmd = parser.parse("I9 9")
        assert cmd.command_type == CommandType.PLACE
        assert cmd.row == 8
        assert cmd.col == 8
        assert cmd.value == 9

    def test_place_lowercase_cell(self, parser):
        cmd = parser.parse("a3 4")
        assert cmd.command_type == CommandType.PLACE
        assert cmd.row == 0
        assert cmd.col == 2

    def test_place_with_extra_whitespace(self, parser):
        cmd = parser.parse("  C5  7  ")
        assert cmd.command_type == CommandType.PLACE
        assert cmd.value == 7


# ---------------------------------------------------------------------------
# CLEAR commands
# ---------------------------------------------------------------------------

class TestClearCommands:
    def test_clear_c5(self, parser):
        cmd = parser.parse("C5 clear")
        assert cmd.command_type == CommandType.CLEAR
        assert cmd.row == 2
        assert cmd.col == 4

    def test_clear_uppercase(self, parser):
        cmd = parser.parse("D2 CLEAR")
        assert cmd.command_type == CommandType.CLEAR

    def test_clear_has_no_value(self, parser):
        cmd = parser.parse("E6 clear")
        assert cmd.value is None


# ---------------------------------------------------------------------------
# Invalid inputs
# ---------------------------------------------------------------------------

class TestInvalidInputs:
    def test_empty_string(self, parser):
        cmd = parser.parse("")
        assert cmd.command_type == CommandType.INVALID

    def test_whitespace_only(self, parser):
        cmd = parser.parse("   ")
        assert cmd.command_type == CommandType.INVALID

    def test_unknown_keyword(self, parser):
        cmd = parser.parse("solve")
        assert cmd.command_type == CommandType.INVALID

    def test_cell_out_of_row_range(self, parser):
        cmd = parser.parse("Z3 4")
        assert cmd.command_type == CommandType.INVALID

    def test_cell_out_of_col_range(self, parser):
        cmd = parser.parse("A0 4")
        assert cmd.command_type == CommandType.INVALID

    def test_value_zero_is_invalid(self, parser):
        cmd = parser.parse("A3 0")
        assert cmd.command_type == CommandType.INVALID

    def test_value_ten_is_invalid(self, parser):
        cmd = parser.parse("A3 10")
        assert cmd.command_type == CommandType.INVALID

    def test_non_numeric_value(self, parser):
        cmd = parser.parse("A3 x")
        assert cmd.command_type == CommandType.INVALID

    def test_cell_with_missing_action(self, parser):
        cmd = parser.parse("A3")
        assert cmd.command_type == CommandType.INVALID

    def test_error_message_is_non_empty_for_invalid(self, parser):
        cmd = parser.parse("BOGUS")
        assert len(cmd.error_message) > 0


# ---------------------------------------------------------------------------
# Command is immutable (frozen dataclass)
# ---------------------------------------------------------------------------

class TestCommandImmutability:
    def test_command_is_frozen(self, parser):
        cmd = parser.parse("hint")
        with pytest.raises((AttributeError, TypeError)):
            cmd.command_type = CommandType.QUIT  # type: ignore[misc]
