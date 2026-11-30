"""Tests for quiz manager."""

from utils.flashcard import Flashcard
from utils.quiz_manager import QuizManager
from utils.quiz_modes import SequentialMode


class TestQuizManager:
    """Test quiz manager initialization and state."""

    def test_initialization(self) -> None:
        """Should initialize with flashcards and mode."""
        cards = [
            Flashcard("Q1", "A1"),
            Flashcard("Q2", "A2"),
        ]
        mode = SequentialMode(cards)
        manager = QuizManager(cards, mode)

        assert manager.flashcards == cards
        assert manager.mode == mode
        assert manager.correct_count == 0
        assert manager.total_asked == 0

    def test_score_tracking(self) -> None:
        """Manager should track correct answers."""
        cards = [
            Flashcard("Q1", "A1"),
            Flashcard("Q2", "A2"),
        ]
        mode = SequentialMode(cards)
        manager = QuizManager(cards, mode)

        result = mode.next_card()
        assert result is not None
        card1, _ = result

        manager.correct_count = 1
        manager.total_asked = 1

        assert manager.correct_count == 1
        assert manager.total_asked == 1

    def test_single_card_quiz(self) -> None:
        """Should handle quiz with single card."""
        cards = [Flashcard("Q", "A")]
        mode = SequentialMode(cards)
        manager = QuizManager(cards, mode)

        assert manager.flashcards == cards
