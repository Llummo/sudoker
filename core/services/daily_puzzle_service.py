from typing import Protocol

from core.models.entities.puzzle import Puzzle
from core.models.types.difficulty import Difficulty
from infrastructure.puzzle_repository import PuzzleRepository


class PuzzleGenerator(Protocol):

    def generate_daily(self, date: str, target: Difficulty) -> Puzzle:
        ...

    def generate_random(self, date: str, target: Difficulty) -> Puzzle:
        ...


class DailyPuzzleService:

    def __init__(self, generator: PuzzleGenerator, repository: PuzzleRepository):
        self._generator = generator
        self._repository = repository

    def get_daily_puzzle(self, date: str, difficulty: Difficulty) -> Puzzle:
        cached = self._repository.find_by_date_and_difficulty(date, difficulty)
        if cached is not None:
            return cached

        puzzle = self._generator.generate_daily(date, difficulty)
        self._repository.save(puzzle)
        return puzzle

    # New puzzle every time (only for /dev demos). It is saved with an id so its
    # score can be checked and go to that day's ranking
    def get_random_puzzle(self, date: str, difficulty: Difficulty) -> Puzzle:
        puzzle = self._generator.generate_random(date, difficulty)
        return self._repository.save_random(puzzle)
