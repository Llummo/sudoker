import os

from core.models.types.difficulty import Difficulty


class DifficultyGrader:
    """TEMPORARY grader: grading by trials is not implemented yet.

    Every puzzle is graded with the default difficulty (DEFAULT_DIFFICULTY:
    EASY | MEDIUM | HARD, MEDIUM if unset) at distance 0 from any target, so
    the Generator keeps its first attempt.
    """

    def __init__(self, default: Difficulty | None = None):
        self._default = default or Difficulty(
            os.environ.get("DEFAULT_DIFFICULTY", Difficulty.MEDIUM.value).upper()
        )

    def evaluate(self, trials: int) -> Difficulty:
        return self._default

    def distance(self, trials: int, target: Difficulty) -> int:
        return 0
