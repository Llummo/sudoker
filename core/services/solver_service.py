
from core.engine.solver import Solver
from core.models.entities.board import Board
from core.models.entities.solve_result import SolveResult



class SolverService:

    _solver: Solver
    def __init__(self, solver : Solver):
        self._solver = solver

    def get_solve_result(self, grid : list[list[int]], board : Board) -> SolveResult:
        _board = board.from_matrix(grid)

        result = self._solver.solve(_board)

        return result
        
        


