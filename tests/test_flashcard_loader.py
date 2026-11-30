"""Tests for flashcard loading (required test names)."""

import json
import pytest
from pathlib import Path
from tempfile import TemporaryDirectory

from utils.data_loader import FlashcardLoadError, load_flashcards


def test_load_valid_flashcards_array() -> None:
    """Required test: Load valid flashcards from array format."""
    with TemporaryDirectory() as tmpdir:
        filepath = Path(tmpdir) / "test.json"
        data = [
            {"front": "Q1", "back": "A1"},
            {"front": "Q2", "back": "A2"},
        ]
        with open(filepath, "w") as f:
            json.dump(data, f)

        cards = load_flashcards(str(filepath))
        assert len(cards) == 2
        assert cards[0].front == "Q1"
        assert cards[0].back == "A1"


def test_load_invalid_json() -> None:
    """Required test: Raise error on invalid JSON."""
    with TemporaryDirectory() as tmpdir:
        filepath = Path(tmpdir) / "test.json"
        with open(filepath, "w") as f:
            f.write("{ invalid json ]")

        with pytest.raises(FlashcardLoadError, match="Invalid JSON"):
            load_flashcards(str(filepath))


def test_load_missing_required_field() -> None:
    """Required test: Raise error when required field is missing."""
    with TemporaryDirectory() as tmpdir:
        filepath = Path(tmpdir) / "test.json"
        data = [{"front": "Q1"}]  # missing 'back' field
        with open(filepath, "w") as f:
            json.dump(data, f)

        with pytest.raises(FlashcardLoadError, match="empty or missing 'back'"):
            load_flashcards(str(filepath))
