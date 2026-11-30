"""Run an interactive quiz session."""

import sys
from typing import List

from utils.flashcard import Flashcard
from utils.quiz_modes import QuizMode


class Colors:
    """ANSI color codes for terminal output."""

    GREEN = "\033[92m"
    RED = "\033[91m"
    RESET = "\033[0m"


class QuizManager:
    """Manages a quiz session, handling user interaction and scoring."""

    def __init__(self, flashcards: List[Flashcard], mode: QuizMode) -> None:
        """
        Initialize a quiz session.

        Args:
            flashcards: List of flashcards (for reference).
            mode: QuizMode instance to control card presentation.
        """
        self.flashcards = flashcards
        self.mode = mode
        self.correct_count = 0
        self.total_asked = 0

    def run(self) -> None:
        """Run the interactive quiz."""
        print(f"\n{'='*60}")
        print(f"Flashcard Quizzer - {self.mode.__class__.__name__}")
        print(f"Total cards: {len(self.flashcards)}")
        print(f"{'='*60}\n")

        try:
            while True:
                result = self.mode.next_card()
                if result is None:
                    break

                card, _idx = result
                self.total_asked += 1

                print(f"Card {self.total_asked}/{len(self.flashcards)}")
                print(f"Q: {card.front}")
                answer = input("Your answer: ").strip()

                if answer.lower() == "exit":
                    print("\nQuiz exited.\n")
                    return

                print(f"A: {card.back}\n")

                if answer.lower() == card.back.lower():
                    print(f"{Colors.GREEN}✓ Correct!{Colors.RESET}\n")
                    self.correct_count += 1
                    self.mode.mark_correct(card)
                else:
                    print(f"{Colors.RED}✗ Incorrect.{Colors.RESET}\n")
                    self.mode.mark_incorrect(card)

            self._print_summary()
        except KeyboardInterrupt:
            print("\n\nQuiz interrupted.\n")
            sys.exit(0)

    def _print_summary(self) -> None:
        """Print quiz summary and score."""
        print(f"{'='*60}")
        print("Quiz Complete!")
        print(f"Score: {self.correct_count}/{self.total_asked}")
        if self.total_asked > 0:
            percentage = self.correct_count / self.total_asked * 100
        else:
            percentage = 0
        print(f"Percentage: {percentage:.1f}%")
        print(f"{'='*60}\n")
