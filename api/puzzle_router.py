import os
from datetime import date as Date
from functools import lru_cache

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from core.engine.solver import Solver
from core.models.entities.puzzle import Puzzle
from core.models.entities.solve_result import SolveResult
from core.models.types.difficulty import Difficulty
from core.services.daily_puzzle_service import DailyPuzzleService, PuzzleGenerator
from core.services.solver_service import SolverService
from infrastructure.puzzle_repository import PostgresPuzzleRepository

class SolveRequest(BaseModel):
    grid : list[list[int]]


class SolveResponse(BaseModel):
    solution: list[list[int]] | None
    solutions_count: int
    trials: int 
    unique : bool


    # Assembler from entity to DTO
    @classmethod
    def from_entity(cls,  entity : SolveResult) -> "SolveResponse":
        return cls(
            solutions_count = entity.solutions_count,
            solution = entity.solutions_list,
            unique=entity.solutions_count == 1,
            trials = entity.trials_count
        )


class PuzzleResponse(BaseModel):
    date: str
    difficulty: Difficulty
    initial_grid: list[list[int]]
    solution_grid: list[list[int]]
    trials: int
    id: int | None = None

    @classmethod
    def from_entity(cls, puzzle: Puzzle) -> "PuzzleResponse":
        return cls(
            date=puzzle.date,
            difficulty=puzzle.difficulty,
            initial_grid=puzzle.initial_grid,
            solution_grid=puzzle.solution_grid,
            trials=puzzle.trials,
            id=puzzle.id,
        )


def build_generator() -> PuzzleGenerator:
    # PUZZLE_ENGINE=real (por defecto) usa el Generator del engine con Solver y
    # DifficultyGrader. PUZZLE_ENGINE=placeholder usa el generador temporal.
    if os.environ.get("PUZZLE_ENGINE", "real").lower() == "real":
        from core.engine.difficulty_grader import DifficultyGrader
        from core.engine.generator import Generator
        from core.engine.solver import Solver

        return Generator(Solver(), DifficultyGrader())

    from core.engine.placeholder_generator import PlaceholderGenerator

    return PlaceholderGenerator()


@lru_cache
def get_puzzle_service() -> DailyPuzzleService:
    generator = build_generator()
    repository = PostgresPuzzleRepository()
    return DailyPuzzleService(generator, repository)


router = APIRouter(prefix="/puzzles", tags=["puzzles"])


@router.get("/daily", response_model=PuzzleResponse)
def get_today_puzzle(
    difficulty: Difficulty = Query(Difficulty.MEDIUM),
    service: DailyPuzzleService = Depends(get_puzzle_service),
) -> PuzzleResponse:
    puzzle = service.get_daily_puzzle(Date.today().isoformat(), difficulty)
    return PuzzleResponse.from_entity(puzzle)


# Has to be before /{puzzle_date}, if not "random" is read as a date
@router.get("/random", response_model=PuzzleResponse)
def get_random_puzzle(
    difficulty: Difficulty = Query(Difficulty.MEDIUM),
    service: DailyPuzzleService = Depends(get_puzzle_service),
) -> PuzzleResponse:
    puzzle = service.get_random_puzzle(Date.today().isoformat(), difficulty)
    return PuzzleResponse.from_entity(puzzle)


@router.get("/{puzzle_date}", response_model=PuzzleResponse)
def get_puzzle_by_date(
    puzzle_date: Date,
    difficulty: Difficulty = Query(Difficulty.MEDIUM),
    service: DailyPuzzleService = Depends(get_puzzle_service),
) -> PuzzleResponse:
    puzzle = service.get_daily_puzzle(puzzle_date.isoformat(), difficulty)
    return PuzzleResponse.from_entity(puzzle)


@router.post("/solve", response_model=SolveResponse)
def solve_puzzle(request: SolveRequest) -> SolveResponse:
    service = SolverService(Solver())
    try:
        result = service.get_solve_result(request.grid)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    return SolveResponse.from_entity(result)
