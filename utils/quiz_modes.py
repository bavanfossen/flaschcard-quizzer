"""Quiz presentation modes."""

import random
from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from utils.flashcard import Flashcard


class QuizMode(ABC):
    """Abstract base class for quiz modes."""

    def __init__(self, flashcards: List[Flashcard]) -> None:
        """
        Initialize quiz mode.

        Args:
            flashcards: List of flashcards to quiz on.
        """
        self.flashcards = flashcards
        self.reset()

    @abstractmethod
    def reset(self) -> None:
        """Reset the quiz mode to present cards from the beginning."""
        pass

    @abstractmethod
    def next_card(self) -> Optional[Tuple[Flashcard, int]]:
        """
        Get the next flashcard to present.

        Returns:
            Tuple of (Flashcard, index_in_original_deck) or None if done.
        """
        pass

    @abstractmethod
    def mark_correct(self, card: Flashcard) -> None:
        """Mark a card as answered correctly."""
        pass

    @abstractmethod
    def mark_incorrect(self, card: Flashcard) -> None:
        """Mark a card as answered incorrectly."""
        pass


class SequentialMode(QuizMode):
    """Present cards in original deck order."""

    def reset(self) -> None:
        """Reset position to start of deck."""
        self.position = 0

    def next_card(self) -> Optional[Tuple[Flashcard, int]]:
        """
        Get next card in sequential order.

        Returns:
            Tuple of (card, original_index) or None if all cards shown.
        """
        if self.position >= len(self.flashcards):
            return None

        card = self.flashcards[self.position]
        idx = self.position
        self.position += 1
        return (card, idx)

    def mark_correct(self, card: Flashcard) -> None:
        """No-op in sequential mode."""
        pass

    def mark_incorrect(self, card: Flashcard) -> None:
        """No-op in sequential mode."""
        pass


class RandomMode(QuizMode):
    """Present cards in randomized order."""

    def reset(self) -> None:
        """Shuffle cards and reset position."""
        self.shuffled: List[Tuple[Flashcard, int]] = []
        self.position = 0
        self._initialize_shuffled()

    def _initialize_shuffled(self) -> None:
        """Create shuffled list with original indices."""
        indexed = [(card, idx) for idx, card in enumerate(self.flashcards)]
        random.shuffle(indexed)
        self.shuffled = indexed

    def next_card(self) -> Optional[Tuple[Flashcard, int]]:
        """
        Get next card in randomized order.

        Returns:
            Tuple of (card, original_index) or None if all cards shown.
        """
        if self.position >= len(self.shuffled):
            return None

        card, idx = self.shuffled[self.position]
        self.position += 1
        return (card, idx)

    def mark_correct(self, card: Flashcard) -> None:
        """No-op in random mode."""
        pass

    def mark_incorrect(self, card: Flashcard) -> None:
        """No-op in random mode."""
        pass


class AdaptiveMode(QuizMode):
    """
    Present cards adaptively, prioritizing incorrectly answered cards.

    Algorithm:
    - Track incorrect cards separately
    - After showing all cards once, repeat incorrect cards
    - Repeat until all cards answered correctly
    - Each pass shows only the remaining missed cards
    """

    def reset(self) -> None:
        """Initialize tracking for adaptive mode."""
        self.to_practice: List[Tuple[Flashcard, int]] = [
            (card, idx) for idx, card in enumerate(self.flashcards)
        ]
        self.correct_this_pass: set = set()
        self.position = 0
        random.shuffle(self.to_practice)

    def next_card(self) -> Optional[Tuple[Flashcard, int]]:
        """
        Get next card for this pass.

        Returns:
            Tuple of (card, original_index) or None if pass complete.
        """
        if self.position >= len(self.to_practice):
            self._finish_pass()
            return None

        card, idx = self.to_practice[self.position]
        self.position += 1
        return (card, idx)

    def mark_correct(self, card: Flashcard) -> None:
        """Mark correct; remove from practice after pass completes."""
        self.correct_this_pass.add(id(card))

    def mark_incorrect(self, card: Flashcard) -> None:
        """Mark a card as incorrect; it stays for next pass."""
        pass

    def _finish_pass(self) -> None:
        """Remove correctly answered cards and prepare for next pass."""
        self.to_practice = [
            (c, i) for c, i in self.to_practice if id(c) not in self.correct_this_pass
        ]
        self.correct_this_pass.clear()
        self.position = 0

        if self.to_practice:
            random.shuffle(self.to_practice)
