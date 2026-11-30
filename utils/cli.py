"""Command-line interface for the flashcard quizzer."""

import argparse
import sys
from typing import Dict, Optional, Tuple, Type

from utils.data_loader import FlashcardLoadError, load_flashcards
from utils.quiz_manager import QuizManager
from utils.quiz_modes import AdaptiveMode, QuizMode, RandomMode, SequentialMode

VALID_MODES = {"sequential", "random", "adaptive"}


def create_mode(mode_name: str, flashcards: list) -> QuizMode:
    """
    Create a quiz mode instance from a mode name.

    Args:
        mode_name: Name of the mode
            ('sequential', 'random', 'adaptive').
        flashcards: List of flashcards to use.

    Returns:
        QuizMode instance.

    Raises:
        ValueError: If mode_name is invalid.
    """
    mode_map: Dict[str, Type[QuizMode]] = {
        "sequential": SequentialMode,
        "random": RandomMode,
        "adaptive": AdaptiveMode,
    }

    if mode_name not in mode_map:
        valid = ", ".join(sorted(VALID_MODES))
        raise ValueError(f"Invalid mode '{mode_name}'. Valid: {valid}")

    return mode_map[mode_name](flashcards)


def main() -> None:
    """
    Flashcard Quizzer: Load flashcards from JSON and quiz yourself.

    Supports two JSON formats:
    - Array: [{"front": "...", "back": "..."}, ...]
    - Object: {"cards": [{"front": "...", "back": "..."}, ...]}
    """
    parser = argparse.ArgumentParser(
        description="Flashcard Quizzer: Load flashcards from JSON and quiz yourself.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Examples:\n"
        "  python main.py --mode sequential --file data/glossary.json\n"
        "  python main.py -m random -f data/python_basics.json\n"
        "  python main.py -m adaptive --file data/glossary.json\n"
        "  python main.py --stats --file data/glossary.json",
    )
    parser.add_argument(
        "--mode",
        "-m",
        type=str,
        help="Quiz mode: sequential, random, or adaptive",
    )
    parser.add_argument(
        "--file",
        "-f",
        type=str,
        help="Path to JSON deck",
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="Display statistics for the deck without quizzing",
    )

    args = parser.parse_args()

    try:
        if args.stats:
            if not args.file:
                raise ValueError("--file is required with --stats")
            flashcards = load_flashcards(args.file)
            print(f"\nDeck Statistics: {args.file}")
            print(f"Total cards: {len(flashcards)}")
            print(f"{'='*60}\n")
            return

        mode, file = _validate_inputs(args.mode, args.file)
        flashcards = load_flashcards(file)
        quiz_mode = create_mode(mode, flashcards)
        manager = QuizManager(flashcards, quiz_mode)
        manager.run()
    except FlashcardLoadError as e:
        print(f"Error loading flashcards: {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def _validate_inputs(mode: Optional[str], file: Optional[str]) -> Tuple[str, str]:
    """
    Validate and provide defaults for CLI inputs.

    Args:
        mode: Mode option from CLI.
        file: File option from CLI.

    Returns:
        Tuple of (mode, file) validated values.

    Raises:
        ValueError: If required inputs are missing or invalid.
    """
    if not mode:
        opts = "sequential, random, adaptive"
        raise ValueError(f"--mode is required. Options: {opts}")
    if not file:
        raise ValueError("--file is required")

    if mode not in VALID_MODES:
        valid = ", ".join(sorted(VALID_MODES))
        raise ValueError(f"Invalid mode '{mode}'. Valid: {valid}")

    return mode, file


if __name__ == "__main__":
    main()
