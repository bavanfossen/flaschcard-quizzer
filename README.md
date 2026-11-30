

# Flashcard Quizzer

A command-line application that loads flashcards from JSON files and quizzes you in sequential, random, or adaptive modes.

## Features

- **Multiple Quiz Modes:**
  - **Sequential**: Present flashcards in original deck order
  - **Random**: Shuffle cards and present in random order
  - **Adaptive**: Prioritize incorrectly answered cards for extra practice
- **Flexible JSON Formats:** Support for both array and object-wrapped flashcard formats
- **Clear Feedback**: Immediate answer feedback and final score report
- **Comprehensive Testing**: 56 unit tests with 93% code coverage
- **Type Safety**: Full type hints and mypy compatibility

## Installation

```bash
# Install dependencies
python -m pip install -r requirements.txt
```

## Usage

```bash
# View help
python main.py --help

# Sequential mode (original order)
python main.py --mode sequential --file data/glossary.json

# Random mode (shuffled)
python main.py -m random -f data/glossary.json

# Adaptive mode (extra practice on missed cards)
python main.py -m adaptive --file data/python_basics.json

# View deck statistics without quizzing
python main.py --stats --file data/glossary.json
```

## Interactive Features

- **Answer Feedback:** Correct answers display in green, incorrect answers in red
- **Quick Exit:** Type "exit" at the answer prompt to quit gracefully
- **Interrupt Handling:** Press Ctrl+C to interrupt at any time without errors
- **Statistics:** Use `--stats` to view deck statistics without taking a quiz

## Supported JSON Formats

The application supports two JSON deck formats:

**Array Format** (see `data/glossary.json`):
```json
[
  {"front": "API", "back": "Application Programming Interface"},
  {"front": "CDN", "back": "Content Delivery Network"}
]
```

**Object Format** (see `data/python_basics.json`):
```json
{
  "cards": [
    {"front": "Which keyword defines a function?", "back": "def"},
    {"front": "Which built-in returns list length?", "back": "len"}
  ]
}
```

## Development

### Running Tests

```bash
# Run all tests
python -m pytest

# Run with coverage report
python -m pytest --cov=. --cov-report=html
```

### Code Quality Checks

```bash
# Format code with Black
python -m black .

# Lint with Flake8
python -m flake8 .

# Type check with mypy
python -m mypy .

# All checks together
python -m pytest --cov=. && python -m black --check . && python -m flake8 . && python -m mypy .
```

## Code Structure

- **main.py** - Entry point (CLI wrapper)
- **utils/flashcard.py** - Flashcard data model
- **utils/data_loader.py** - JSON loading and validation
- **utils/quiz_modes.py** - Quiz mode implementations (Sequential, Random, Adaptive)
- **utils/quiz_manager.py** - Quiz session management and user interaction
- **utils/cli.py** - Command-line interface (argparse-based)
- **tests/** - Comprehensive unit test suite

## Adaptive Mode Algorithm

Adaptive mode implements a simple but effective learning algorithm:

1. **First Pass:** Present all flashcards in random order
2. **Tracking:** Mark cards as correct or incorrect during presentation
3. **Filtering:** After each pass, remove all cards marked correct
4. **Repetition:** Repeat the remaining cards in a new shuffled order
5. **Completion:** Stop when all cards are answered correctly

This ensures incorrect cards get more practice while already-mastered cards are removed from future rounds.

## Validation and Error Handling

The application validates:
- **File existence** and readability
- **JSON syntax** with helpful parse error messages
- **Deck structure** (must be array or object with "cards" field)
- **Card completeness** (each card must have non-empty front and back)
- **CLI inputs** (mode and file are required; mode must be valid)

Error messages include context (file path, card index) to help users debug issues quickly.


## License

[License](../../LICENSE.txt)
