"""Flashcard data model."""

from dataclasses import dataclass


@dataclass
class Flashcard:
    """A single flashcard with front (question) and back (answer)."""

    front: str
    back: str
