
from core.engine.solver import Solver
from core.models.entities.board import Board
from core.models.entities.solve_result import SolveResult



class SolverService:

    _solver: Solver
    def __init__(self, solver : Solver):
        self._solver = solver

    def get_solve_result(self, grid : list[list[int]]) -> SolveResult:
        self._validate(grid)
        _board = Board.from_matrix(grid)

        result = self._solver.solve(_board)

        return result
        
        

    # Raises ValueError if the grid is not a valid 9x9 sudoku (0 = empty cell)
    def _validate(self, grid : list[list[int]]) -> None:
        # Checks the size and the values
        if len(grid) != 9:
            raise ValueError("grid must be 9x9")
        for row in grid:
            if len(row) != 9:
                raise ValueError("grid must be 9x9")
            for value in row:
                if value < 0 or value > 9:
                    raise ValueError("values must be between 0 and 9")

        # Checks every row
        for row in range(9):
            line = []
            for col in range(9):
                line.append(grid[row][col])
            self._check_repeated(line)

        # Checks every column
        for col in range(9):
            line = []
            for row in range(9):
                line.append(grid[row][col])
            self._check_repeated(line)

        # Checks every 3x3 box
        for box_row in (0, 3, 6):
            for box_col in (0, 3, 6):
                line = []
                for row in range(box_row, box_row + 3):
                    for col in range(box_col, box_col + 3):
                        line.append(grid[row][col])
                self._check_repeated(line)

    # Raises ValueError if a number appears twice (0 = empty, ignored)
    def _check_repeated(self, line : list[int]) -> None:
        seen = set()
        for value in line:
            if value == 0:
                continue
            if value in seen:
                raise ValueError("grid has repeated values in a row, column or box")
            seen.add(value)
