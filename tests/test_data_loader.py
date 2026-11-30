"""Tests for the flashcard data loader."""

import json
import pytest
from pathlib import Path
from tempfile import TemporaryDirectory

from utils.data_loader import FlashcardLoadError, load_flashcards
from utils.flashcard import Flashcard


class TestLoadFlashcardsArrayFormat:
    """Test loading flashcards from array format."""

    def test_load_array_format(self) -> None:
        """Load valid array format deck."""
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
            assert cards[1].front == "Q2"
            assert cards[1].back == "A2"

    def test_array_single_card(self) -> None:
        """Load array with single card."""
        with TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test.json"
            data = [{"front": "Only", "back": "Card"}]
            with open(filepath, "w") as f:
                json.dump(data, f)

            cards = load_flashcards(str(filepath))
            assert len(cards) == 1
            assert cards[0].front == "Only"

    def test_array_whitespace_trimming(self) -> None:
        """Whitespace should be trimmed from front and back."""
        with TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test.json"
            data = [{"front": "  Q1  ", "back": "  A1  "}]
            with open(filepath, "w") as f:
                json.dump(data, f)

            cards = load_flashcards(str(filepath))
            assert cards[0].front == "Q1"
            assert cards[0].back == "A1"


class TestLoadFlashcardsObjectFormat:
    """Test loading flashcards from wrapped object format."""

    def test_load_object_format(self) -> None:
        """Load valid object format deck."""
        with TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test.json"
            data = {
                "cards": [
                    {"front": "Q1", "back": "A1"},
                    {"front": "Q2", "back": "A2"},
                ]
            }
            with open(filepath, "w") as f:
                json.dump(data, f)

            cards = load_flashcards(str(filepath))
            assert len(cards) == 2
            assert cards[0].front == "Q1"

    def test_object_format_ignores_other_fields(self) -> None:
        """Object format should ignore fields other than 'cards'."""
        with TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test.json"
            data = {
                "title": "Test Deck",
                "cards": [{"front": "Q", "back": "A"}],
                "metadata": {"version": 1},
            }
            with open(filepath, "w") as f:
                json.dump(data, f)

            cards = load_flashcards(str(filepath))
            assert len(cards) == 1


class TestLoadFlashcardsValidation:
    """Test validation of flashcard data."""

    def test_missing_front_field(self) -> None:
        """Should raise error if front field is missing."""
        with TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test.json"
            data = [{"back": "A1"}]
            with open(filepath, "w") as f:
                json.dump(data, f)

            with pytest.raises(FlashcardLoadError, match="empty or missing 'front'"):
                load_flashcards(str(filepath))

    def test_missing_back_field(self) -> None:
        """Should raise error if back field is missing."""
        with TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test.json"
            data = [{"front": "Q1"}]
            with open(filepath, "w") as f:
                json.dump(data, f)

            with pytest.raises(FlashcardLoadError, match="empty or missing 'back'"):
                load_flashcards(str(filepath))

    def test_empty_front_field(self) -> None:
        """Should raise error if front field is empty string."""
        with TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test.json"
            data = [{"front": "", "back": "A1"}]
            with open(filepath, "w") as f:
                json.dump(data, f)

            with pytest.raises(FlashcardLoadError, match="empty or missing 'front'"):
                load_flashcards(str(filepath))

    def test_empty_back_field(self) -> None:
        """Should raise error if back field is empty string."""
        with TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test.json"
            data = [{"front": "Q1", "back": ""}]
            with open(filepath, "w") as f:
                json.dump(data, f)

            with pytest.raises(FlashcardLoadError, match="empty or missing 'back'"):
                load_flashcards(str(filepath))

    def test_whitespace_only_fields(self) -> None:
        """Whitespace-only fields should be treated as empty."""
        with TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test.json"
            data = [{"front": "   ", "back": "A1"}]
            with open(filepath, "w") as f:
                json.dump(data, f)

            with pytest.raises(FlashcardLoadError, match="empty or missing 'front'"):
                load_flashcards(str(filepath))


class TestLoadFlashcardsFileHandling:
    """Test file handling and error cases."""

    def test_file_not_found(self) -> None:
        """Should raise error if file doesn't exist."""
        with pytest.raises(FlashcardLoadError, match="File not found"):
            load_flashcards("nonexistent.json")

    def test_invalid_json(self) -> None:
        """Should raise error if JSON is malformed."""
        with TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test.json"
            with open(filepath, "w") as f:
                f.write("{ invalid json }")

            with pytest.raises(FlashcardLoadError, match="Invalid JSON"):
                load_flashcards(str(filepath))

    def test_empty_file(self) -> None:
        """Should raise error if file is empty."""
        with TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test.json"
            with open(filepath, "w") as f:
                f.write("")

            with pytest.raises(FlashcardLoadError):
                load_flashcards(str(filepath))


class TestLoadFlashcardsStructure:
    """Test deck structure validation."""

    def test_empty_array_deck(self) -> None:
        """Should raise error if array deck is empty."""
        with TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test.json"
            data: list = []
            with open(filepath, "w") as f:
                json.dump(data, f)

            with pytest.raises(FlashcardLoadError, match="No valid flashcards"):
                load_flashcards(str(filepath))

    def test_empty_cards_array(self) -> None:
        """Should raise error if 'cards' array is empty."""
        with TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test.json"
            data: dict = {"cards": []}
            with open(filepath, "w") as f:
                json.dump(data, f)

            with pytest.raises(FlashcardLoadError, match="No valid flashcards"):
                load_flashcards(str(filepath))

    def test_object_without_cards_field(self) -> None:
        """Should raise error if object has no 'cards' field."""
        with TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test.json"
            data = {"title": "No cards field"}
            with open(filepath, "w") as f:
                json.dump(data, f)

            with pytest.raises(FlashcardLoadError, match="'cards' field"):
                load_flashcards(str(filepath))

    def test_cards_field_not_array(self) -> None:
        """Should raise error if 'cards' field is not an array."""
        with TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test.json"
            data = {"cards": "not an array"}
            with open(filepath, "w") as f:
                json.dump(data, f)

            with pytest.raises(FlashcardLoadError, match="array"):
                load_flashcards(str(filepath))

    def test_top_level_string(self) -> None:
        """Should raise error if top level is a string."""
        with TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test.json"
            with open(filepath, "w") as f:
                json.dump("not a deck", f)

            with pytest.raises(FlashcardLoadError, match="array or object"):
                load_flashcards(str(filepath))

    def test_card_not_object(self) -> None:
        """Should raise error if card item is not an object."""
        with TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test.json"
            data = ["not an object"]
            with open(filepath, "w") as f:
                json.dump(data, f)

            with pytest.raises(FlashcardLoadError, match="not a valid object"):
                load_flashcards(str(filepath))

    def test_error_includes_card_index(self) -> None:
        """Error messages should include the card index for debugging."""
        with TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test.json"
            data = [
                {"front": "Q1", "back": "A1"},
                {"front": "", "back": "A2"},
            ]
            with open(filepath, "w") as f:
                json.dump(data, f)

            with pytest.raises(FlashcardLoadError, match="index 1"):
                load_flashcards(str(filepath))


class TestLoadFlashcardsReturnType:
    """Test return type and structure."""

    def test_returns_flashcard_objects(self) -> None:
        """Should return Flashcard objects, not dicts."""
        with TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test.json"
            data = [{"front": "Q", "back": "A"}]
            with open(filepath, "w") as f:
                json.dump(data, f)

            cards = load_flashcards(str(filepath))
            assert all(isinstance(c, Flashcard) for c in cards)

    def test_preserves_order_array_format(self) -> None:
        """Array format should preserve card order."""
        with TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test.json"
            data = [
                {"front": "First", "back": "1"},
                {"front": "Second", "back": "2"},
                {"front": "Third", "back": "3"},
            ]
            with open(filepath, "w") as f:
                json.dump(data, f)

            cards = load_flashcards(str(filepath))
            assert cards[0].front == "First"
            assert cards[1].front == "Second"
            assert cards[2].front == "Third"
