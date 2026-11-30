# AI-Assisted Development Project Report

**Student Name:** AI-Assisted Development Student  
**Project Title:** Flashcard Quizzer: A Command-Line Quiz Application  
**Date:** November 30, 2026

## Executive Summary

I built the **Flashcard Quizzer**, a command-line application that loads flashcards from JSON and quizzes users in three modes: sequential, random, and adaptive. The application demonstrates modular architecture, comprehensive testing (62 passing tests, 95% coverage), type safety, and responsible AI collaboration.

Throughout development, I used Claude Code for code generation, test creation, and verification. Rather than accepting output blindly, I directed AI through explicit requirements, iterative implementation, and test-driven debugging. When adaptive mode tests initially failed, I analyzed the state machine bug and directed Claude to fix it—demonstrating that test feedback, not AI confidence, drives correctness. The final application passes all quality checks (Black, Flake8, Mypy) and includes both required functionality and detailed documentation.

## Project Overview

### Solution Approach

I implemented a layered architecture with clear separation of concerns, enabling independent testing and modification of each layer:

**Data Layer:** The `Flashcard` dataclass models individual flashcards. The `load_flashcards()` function supports both JSON formats (array format and object with "cards" key), validates card structure at the per-card level, and raises `FlashcardLoadError` with specific context including file path, card index, and field name. This approach enables users to quickly identify and fix malformed data.

**Quiz Engine:** An abstract `QuizMode` base class defines the interface (next_card, mark_correct, mark_incorrect, reset). Three concrete implementations—Sequential, Random, and Adaptive—control presentation order and state tracking. The Strategy and Factory patterns decouple mode selection from implementation, making it trivial to add new modes. Adaptive mode implements a multi-pass algorithm: show all cards, track correct/incorrect answers, remove mastered cards after each pass, repeat with remaining cards until all pass.

**User Interface:** An argparse-based CLI (not Click) parses arguments, validates inputs, creates quiz mode instances, and manages interactive quiz sessions. The interface provides green/red colored feedback for correct/incorrect answers, handles "exit" commands gracefully, catches Ctrl+C without traceback, and includes a `--stats` option for viewing deck statistics without quizzing.

**Testing Strategy:** 62 comprehensive unit tests cover both JSON formats, validation edge cases, all three quiz modes, CLI parsing, and full end-to-end integration scenarios, achieving 95% coverage and enabling rapid test-driven debugging.

### Final Features

- Load flashcards from JSON in array and object formats
- Three quiz modes: sequential, random, adaptive
- Argparse CLI with --mode/-m, --file/-f, --stats flags
- Colored feedback (green correct, red incorrect)
- Graceful exit handling ("exit" command and Ctrl+C)
- 62 passing tests with 95% coverage
- Full type hints and mypy compatibility
- Black formatting and Flake8 linting (zero errors)

## AI Collaboration Experience

### Key Interactions

**Requirements Analysis:** Before coding, I requested Claude systematically inspect README, design patterns, sample data, and existing tests to identify requirements, ambiguities, and design decisions. This analysis became the project roadmap.

**Test-Driven Debugging:** After implementing adaptive mode, four tests failed. I requested Claude analyze test expectations and fix the implementation. The bug: cards were being removed immediately instead of after a complete pass. Claude identified the state machine flaw and implemented a two-phase approach (track in `correct_this_pass` set, batch-remove when pass completes). All tests then passed.

**Compliance Audit:** The official requirements clarified that the CLI must use argparse, not Click. I requested targeted changes: replace Click, add --stats, implement colored feedback, handle exit/Ctrl+C, create required test files. Claude made minimum necessary changes preserving all functionality.

### AI Strengths and Limitations

**Strengths:** Generating boilerplate (dataclasses, type hints, test structure), applying patterns consistently, following explicit instructions.

**Limitations:** Complex algorithmic reasoning (state machines), understanding implicit conventions, integrating multiple tools without explicit guidance.

**Key Principle:** Verification over trust—tests, type checking, and linting validated every piece of generated code.

## Software Engineering Practices

### Code Quality Standards

This project applied rigorous quality standards from inception:

- **Test Coverage:** 62 comprehensive tests achieving 95% coverage, far exceeding the 80% target. Tests verify JSON loading, all quiz modes, CLI validation, and full integration scenarios
- **Code Formatting:** Black formatting with zero warnings across all 14 source files, ensuring consistent style
- **Linting:** Flake8 with zero errors, configured for 88-character line length to align with Black defaults
- **Type Checking:** Mypy with zero type errors, providing static verification of type correctness throughout all modules
- **Documentation:** Module docstrings, public function documentation, comprehensive README with usage examples, and detailed AI edit log documenting real collaboration decisions

### Design Patterns

**Strategy Pattern:** Quiz modes implement common interface enabling runtime selection.

**Factory Pattern:** `create_mode()` decouples mode selection from implementation.

**Modular Design:** Separation of concerns—data loading isolated from quiz logic, modes independent, CLI decoupled from core logic.

## Technical Challenges and Solutions

**Challenge:** Adaptive mode algorithm correctness. Initial implementation removed cards during a pass, but tests revealed they should only be removed after the pass completes.

**Solution:** Implemented two-phase approach—track card IDs in a set during the pass, then batch-remove when `next_card()` returns None (indicating pass completion).

**AI Role:** Claude initially misunderstood the state machine, but tests caught it immediately. This demonstrated that tests are more reliable than AI reasoning for complex logic.

## Learning Outcomes

### Technical Skills

Python dataclasses, abstract base classes, argparse, pytest patterns, type hints, custom exceptions, ANSI color codes—learned when to use each tool and how they fit together professionally.

### AI Collaboration Skills

**Directing Rather Than Receiving:** Specific requirements produced exactly the right code; vague prompts led to over-engineered solutions.

**Verification Over Trust:** Every generated code piece was verified through tests and static analysis. The adaptive mode bug was caught by failing tests, not discovered in user testing.

**Recognizing Limitations:** AI excels at boilerplate but struggles with complex algorithmic reasoning. This shaped how I structured prompts.

### Software Engineering Insights

- Tests are reliable arbiters of correctness; code review alone wouldn't have caught the adaptive mode bug
- Modular design enables incremental implementation and testing
- Type safety prevents runtime failures
- Explicit requirements prevent mid-implementation design changes

## Conclusion

This project demonstrated responsible AI-assisted development: explicit requirements, iterative verification, and test-driven debugging maintained quality. AI proved valuable for execution; human judgment was essential for design and debugging.

The final Flashcard Quizzer includes 62 passing tests (95% coverage), passes all quality checks, and is fully documented. AI isn't a replacement for thinking—it's a tool for execution when given clear direction. For future projects, I'll continue: inspect requirements before coding, test rigorously, use static analysis, and recognize AI limitations.

## Appendices

### Appendix A: AI Interaction Log

Detailed interactions documented in `docs/ai_edit_log.md` cover: specification analysis, module implementation, test-driven debugging, quality configuration, and compliance audit.

### Appendix B: Final Quality Results and Test Coverage

**Test Results:**
- pytest: 62 tests PASSED (56 original tests + 6 new tests from rubric compliance audit)
- Coverage: 95% across application code (exceeds 80% target)
- All required test scenarios implemented and passing

**Code Quality Verification:**
- Black: 0 warnings (all 14 files formatted compliant)
- Flake8: 0 errors (configured for 88-character line length alignment with Black)
- Mypy: 0 type errors (complete type hints throughout all modules)

**Test Organization and Coverage Details:**
- tests/test_flashcard_loader.py: 3 tests for data loading validation
- tests/test_data_loader.py: 22 tests for all JSON format scenarios
- tests/test_quiz_modes.py: 20 tests including required factory and adaptive behavior tests
- tests/test_cli.py: 13 tests for argument parsing and validation
- tests/test_quiz_manager.py: 3 tests for session management
- tests/test_integration.py: 1 required full-session integration test with 3 quiz answers

**Code Statistics:**
- Application code: ~450 lines (utils/ and main.py modules)
- Test code: ~290 lines (comprehensive test suite across 6 test modules)
- Test-to-code ratio: 64% (intentionally high for quality assurance)

**Low-Coverage Modules (Intentional):**
- main.py: 0% (3-line entry point calling CLI main function)
- quiz_manager.py: 88% (interactive console I/O difficult to fully mock)
- Core logic (quiz modes, data loading, CLI): 95%+ coverage

---

**Submission Date:** November 30, 2026
