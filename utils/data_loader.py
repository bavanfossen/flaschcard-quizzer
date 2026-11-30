"""Load and validate flashcards from JSON files."""

import json
from pathlib import Path
from typing import Any, List

from utils.flashcard import Flashcard


class FlashcardLoadError(Exception):
    """Raised when flashcard data cannot be loaded or validated."""

    pass


def load_flashcards(filepath: str) -> List[Flashcard]:
    """
    Load flashcards from a JSON file.

    Supports two formats:
    1. Array: [{"front": "...", "back": "..."}, ...]
    2. Object: {"cards": [{"front": "...", "back": "..."}, ...]}

    Args:
        filepath: Path to the JSON file.

    Returns:
        List of Flashcard objects.

    Raises:
        FlashcardLoadError: If file is missing, JSON is invalid,
            structure is unsupported, or cards have missing/empty fields.
    """
    path = Path(filepath)

    if not path.exists():
        raise FlashcardLoadError(f"File not found: {filepath}")

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise FlashcardLoadError(f"Invalid JSON in {filepath}: {e}")
    except IOError as e:
        raise FlashcardLoadError(f"Cannot read file {filepath}: {e}")

    cards_list = _extract_cards(data)
    flashcards = []

    for idx, card in enumerate(cards_list):
        try:
            front = card.get("front", "").strip()
            back = card.get("back", "").strip()

            if not front:
                raise FlashcardLoadError(
                    f"Card at index {idx} has empty or missing 'front' field"
                )
            if not back:
                raise FlashcardLoadError(
                    f"Card at index {idx} has empty or missing 'back' field"
                )

            flashcards.append(Flashcard(front=front, back=back))
        except (AttributeError, TypeError) as e:
            msg = f"Card at index {idx} is not a valid object: {e}"
            raise FlashcardLoadError(msg)

    if not flashcards:
        raise FlashcardLoadError("No valid flashcards found in file")

    return flashcards


def _extract_cards(data: Any) -> List[Any]:
    """
    Extract the cards list from loaded JSON data.

    Supports:
    - Array format: [card1, card2, ...]
    - Object format: {"cards": [card1, card2, ...]}

    Args:
        data: Parsed JSON data.

    Returns:
        List of card objects.

    Raises:
        FlashcardLoadError: If structure is not recognized.
    """
    if isinstance(data, list):
        return data
    elif isinstance(data, dict):
        if "cards" in data:
            cards = data["cards"]
            if not isinstance(cards, list):
                raise FlashcardLoadError("Expected 'cards' field to be an array")
            return cards
        else:
            raise FlashcardLoadError(
                "Object format must have a 'cards' field containing an array"
            )
    else:
        raise FlashcardLoadError("Deck must be an array or object with 'cards'")
