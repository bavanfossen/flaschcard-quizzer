"""Tests for quiz modes."""

import pytest
from utils.flashcard import Flashcard
from utils.cli import create_mode
from utils.quiz_modes import AdaptiveMode, QuizMode, RandomMode, SequentialMode


@pytest.fixture
def sample_cards() -> list:
    """Create a sample deck of flashcards."""
    return [
        Flashcard("Q1", "A1"),
        Flashcard("Q2", "A2"),
        Flashcard("Q3", "A3"),
        Flashcard("Q4", "A4"),
        Flashcard("Q5", "A5"),
    ]


class TestSequentialMode:
    """Test sequential mode."""

    def test_presents_cards_in_order(self, sample_cards: list) -> None:
        """Cards should be presented in original order."""
        mode = SequentialMode(sample_cards)

        result1 = mode.next_card()
        assert result1 is not None
        card1, idx1 = result1
        assert card1.front == "Q1"
        assert idx1 == 0

        result2 = mode.next_card()
        assert result2 is not None
        card2, idx2 = result2
        assert card2.front == "Q2"
        assert idx2 == 1

        result3 = mode.next_card()
        assert result3 is not None
        card3, idx3 = result3
        assert card3.front == "Q3"
        assert idx3 == 2

    def test_returns_none_when_exhausted(self, sample_cards: list) -> None:
        """Should return None after all cards shown."""
        mode = SequentialMode(sample_cards)

        for _ in range(len(sample_cards)):
            mode.next_card()

        assert mode.next_card() is None

    def test_reset_starts_over(self, sample_cards: list) -> None:
        """Reset should start from beginning."""
        mode = SequentialMode(sample_cards)
        mode.next_card()
        mode.next_card()

        mode.reset()
        result = mode.next_card()
        assert result is not None
        card, idx = result
        assert card.front == "Q1"
        assert idx == 0

    def test_single_card_deck(self) -> None:
        """Should work with single card deck."""
        cards = [Flashcard("Q", "A")]
        mode = SequentialMode(cards)

        result = mode.next_card()
        assert result is not None
        assert result[0].front == "Q"

        assert mode.next_card() is None

    def test_mark_correct_is_noop(self, sample_cards: list) -> None:
        """Marking correct/incorrect should not affect sequential order."""
        mode = SequentialMode(sample_cards)

        result1 = mode.next_card()
        assert result1 is not None
        card1, _ = result1

        mode.mark_correct(card1)

        result2 = mode.next_card()
        assert result2 is not None
        card2, _ = result2
        assert card2.front == "Q2"

    def test_mark_incorrect_is_noop(self, sample_cards: list) -> None:
        """Marking incorrect should not affect sequential order."""
        mode = SequentialMode(sample_cards)

        result1 = mode.next_card()
        assert result1 is not None
        card1, _ = result1

        mode.mark_incorrect(card1)

        result2 = mode.next_card()
        assert result2 is not None
        card2, _ = result2
        assert card2.front == "Q2"


class TestRandomMode:
    """Test random mode."""

    def test_presents_all_cards_once(self, sample_cards: list) -> None:
        """Should present all cards, possibly in different order."""
        mode = RandomMode(sample_cards)

        cards_seen = []
        while True:
            result = mode.next_card()
            if result is None:
                break
            card, _ = result
            cards_seen.append(card.front)

        assert len(cards_seen) == len(sample_cards)
        assert set(cards_seen) == {"Q1", "Q2", "Q3", "Q4", "Q5"}

    def test_reset_reshuffles(self, sample_cards: list) -> None:
        """Reset should reshuffle cards."""
        mode = RandomMode(sample_cards)

        cards_first = []
        while True:
            result = mode.next_card()
            if result is None:
                break
            card, _ = result
            cards_first.append(card.front)

        mode.reset()

        cards_second = []
        while True:
            result = mode.next_card()
            if result is None:
                break
            card, _ = result
            cards_second.append(card.front)

        assert len(cards_first) == len(cards_second)
        assert set(cards_first) == set(cards_second)

    def test_original_index_preserved(self, sample_cards: list) -> None:
        """Original deck indices should be preserved."""
        mode = RandomMode(sample_cards)

        seen_indices = set()
        while True:
            result = mode.next_card()
            if result is None:
                break
            _, idx = result
            seen_indices.add(idx)

        assert seen_indices == {0, 1, 2, 3, 4}

    def test_mark_operations_are_noop(self, sample_cards: list) -> None:
        """Mark operations should not affect random presentation."""
        mode = RandomMode(sample_cards)

        result1 = mode.next_card()
        assert result1 is not None
        card1, _ = result1

        mode.mark_correct(card1)
        mode.mark_incorrect(card1)

        cards_seen = []
        while True:
            result = mode.next_card()
            if result is None:
                break
            card, _ = result
            cards_seen.append(card)

        assert len(cards_seen) == 4


class TestAdaptiveMode:
    """Test adaptive mode."""

    def test_presents_all_cards_first_pass(self, sample_cards: list) -> None:
        """First pass should present all cards."""
        mode = AdaptiveMode(sample_cards)

        cards_seen = []
        for _ in range(len(sample_cards)):
            result = mode.next_card()
            assert result is not None
            card, _ = result
            cards_seen.append(card)

        assert len(cards_seen) == 5
        assert mode.next_card() is None

    def test_repeats_incorrect_cards(self, sample_cards: list) -> None:
        """Should repeat cards marked as incorrect in second pass."""
        mode = AdaptiveMode(sample_cards)

        cards_first_pass = []
        incorrect_card = None

        for i in range(len(sample_cards)):
            result = mode.next_card()
            assert result is not None
            card, _ = result
            cards_first_pass.append(card)
            if i == 0:
                mode.mark_incorrect(card)
                incorrect_card = card
            elif i == 1:
                mode.mark_correct(card)

        assert mode.next_card() is None

        cards_second_pass = []
        while True:
            result = mode.next_card()
            if result is None:
                break
            card, _ = result
            cards_second_pass.append(card)

        assert incorrect_card in cards_second_pass

    def test_removes_correct_cards_after_pass(self, sample_cards: list) -> None:
        """Should remove cards marked correct from remaining after pass."""
        mode = AdaptiveMode(sample_cards)

        correct_cards = []
        incorrect_card = None

        for i in range(len(sample_cards)):
            result = mode.next_card()
            assert result is not None
            card, _ = result
            if i in [0, 2, 3]:
                mode.mark_correct(card)
                correct_cards.append(card)
            elif i == 1:
                mode.mark_incorrect(card)
                incorrect_card = card

        assert mode.next_card() is None

        cards_second_pass = []
        while True:
            result = mode.next_card()
            if result is None:
                break
            card, _ = result
            cards_second_pass.append(card)

        assert incorrect_card in cards_second_pass
        for card in correct_cards:
            assert card not in cards_second_pass
        assert len(cards_second_pass) == 2

    def test_single_remaining_card(self, sample_cards: list) -> None:
        """Should handle case with single card remaining."""
        mode = AdaptiveMode(sample_cards)

        last_card = None

        for i in range(len(sample_cards)):
            result = mode.next_card()
            assert result is not None
            card, _ = result
            if i < 4:
                mode.mark_correct(card)
            else:
                last_card = card
                mode.mark_incorrect(card)

        assert mode.next_card() is None

        cards_second_pass = []
        while True:
            result = mode.next_card()
            if result is None:
                break
            card, _ = result
            cards_second_pass.append(card)
            mode.mark_correct(card)

        assert len(cards_second_pass) == 1
        assert cards_second_pass[0] == last_card

        result = mode.next_card()
        assert result is None

    def test_all_correct_completes(self, sample_cards: list) -> None:
        """Should complete when all cards answered correctly."""
        mode = AdaptiveMode(sample_cards)

        for _ in range(len(sample_cards)):
            result = mode.next_card()
            assert result is not None
            card, _ = result
            mode.mark_correct(card)

        assert mode.next_card() is None

        assert mode.next_card() is None


class TestQuizModeInterface:
    """Test the abstract interface."""

    def test_sequential_is_quizmode(self, sample_cards: list) -> None:
        """SequentialMode should implement QuizMode."""
        mode = SequentialMode(sample_cards)
        assert isinstance(mode, QuizMode)

    def test_random_is_quizmode(self, sample_cards: list) -> None:
        """RandomMode should implement QuizMode."""
        mode = RandomMode(sample_cards)
        assert isinstance(mode, QuizMode)

    def test_adaptive_is_quizmode(self, sample_cards: list) -> None:
        """AdaptiveMode should implement QuizMode."""
        mode = AdaptiveMode(sample_cards)
        assert isinstance(mode, QuizMode)


def test_quiz_mode_factory(sample_cards: list) -> None:
    """Required test: quiz mode factory creates correct mode types."""
    sequential = create_mode("sequential", sample_cards)
    assert isinstance(sequential, SequentialMode)

    random_mode = create_mode("random", sample_cards)
    assert isinstance(random_mode, RandomMode)

    adaptive = create_mode("adaptive", sample_cards)
    assert isinstance(adaptive, AdaptiveMode)


def test_adaptive_mode_behavior(sample_cards: list) -> None:
    """Required test: adaptive mode repeats incorrect cards across passes."""
    mode = AdaptiveMode(sample_cards)

    correct_in_pass1 = []
    incorrect_in_pass1 = []

    for i in range(len(sample_cards)):
        result = mode.next_card()
        assert result is not None
        card, _ = result
        if i < 2:
            mode.mark_correct(card)
            correct_in_pass1.append(card)
        else:
            mode.mark_incorrect(card)
            incorrect_in_pass1.append(card)

    assert mode.next_card() is None

    cards_in_pass2 = []
    for _ in range(3):
        result = mode.next_card()
        if result is None:
            break
        card, _ = result
        cards_in_pass2.append(card)

    for incorrect in incorrect_in_pass1:
        assert any(c.front == incorrect.front for c in cards_in_pass2)

    for correct in correct_in_pass1:
        assert not any(c.front == correct.front for c in cards_in_pass2)
