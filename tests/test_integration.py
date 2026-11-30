"""Integration tests for the flashcard quizzer."""

from io import StringIO
from unittest.mock import patch
import pytest

from utils.flashcard import Flashcard
from utils.quiz_manager import QuizManager
from utils.quiz_modes import SequentialMode


def test_full_session() -> None:
    """Required test: full quiz session with 3 answers and statistics."""
    flashcards = [
        Flashcard("What is 2+2?", "4"),
        Flashcard("What is 3+3?", "6"),
        Flashcard("What is 4+4?", "8"),
    ]

    mode = SequentialMode(flashcards)
    manager = QuizManager(flashcards, mode)

    mock_inputs = ["4", "7", "8"]

    with patch("builtins.input", side_effect=mock_inputs):
        with patch("sys.stdout", new_callable=StringIO):
            manager.run()

    assert manager.total_asked == 3
    assert manager.correct_count == 2
    percentage = manager.correct_count / manager.total_asked * 100
    assert percentage == pytest.approx(66.666666, rel=0.1)
