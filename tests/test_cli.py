"""Tests for CLI module."""

import pytest
from utils.cli import create_mode, _validate_inputs
from utils.quiz_modes import SequentialMode, RandomMode, AdaptiveMode
from utils.flashcard import Flashcard


class TestCreateMode:
    """Test mode factory."""

    def test_create_sequential_mode(self) -> None:
        """Should create SequentialMode."""
        cards = [Flashcard("Q", "A")]
        mode = create_mode("sequential", cards)
        assert isinstance(mode, SequentialMode)

    def test_create_random_mode(self) -> None:
        """Should create RandomMode."""
        cards = [Flashcard("Q", "A")]
        mode = create_mode("random", cards)
        assert isinstance(mode, RandomMode)

    def test_create_adaptive_mode(self) -> None:
        """Should create AdaptiveMode."""
        cards = [Flashcard("Q", "A")]
        mode = create_mode("adaptive", cards)
        assert isinstance(mode, AdaptiveMode)

    def test_invalid_mode_raises_error(self) -> None:
        """Should raise ValueError for invalid mode."""
        cards = [Flashcard("Q", "A")]
        with pytest.raises(ValueError, match="Invalid mode"):
            create_mode("invalid", cards)

    def test_case_sensitive_mode(self) -> None:
        """Mode names should be case-sensitive (lowercase only)."""
        cards = [Flashcard("Q", "A")]
        with pytest.raises(ValueError):
            create_mode("Sequential", cards)

    def test_mode_receives_cards(self) -> None:
        """Created mode should have access to cards."""
        cards = [Flashcard("Q1", "A1"), Flashcard("Q2", "A2")]
        mode = create_mode("sequential", cards)
        assert mode.flashcards == cards


class TestValidateInputs:
    """Test input validation."""

    def test_valid_inputs(self) -> None:
        """Should accept valid mode and file."""
        mode, file = _validate_inputs("sequential", "test.json")
        assert mode == "sequential"
        assert file == "test.json"

    def test_missing_mode_raises_error(self) -> None:
        """Should raise error if mode is None."""
        with pytest.raises(ValueError, match="--mode is required"):
            _validate_inputs(None, "test.json")

    def test_missing_file_raises_error(self) -> None:
        """Should raise error if file is None."""
        with pytest.raises(ValueError, match="--file is required"):
            _validate_inputs("sequential", None)

    def test_invalid_mode_raises_error(self) -> None:
        """Should raise error for invalid mode."""
        with pytest.raises(ValueError, match="Invalid mode"):
            _validate_inputs("invalid", "test.json")

    def test_all_valid_modes(self) -> None:
        """Should accept all three valid modes."""
        for mode_name in ["sequential", "random", "adaptive"]:
            mode, file = _validate_inputs(mode_name, "test.json")
            assert mode == mode_name

    def test_empty_string_mode_raises_error(self) -> None:
        """Should treat empty string mode as error."""
        with pytest.raises(ValueError):
            _validate_inputs("", "test.json")

    def test_empty_string_file_raises_error(self) -> None:
        """Should treat empty string file as error."""
        with pytest.raises(ValueError):
            _validate_inputs("sequential", "")
