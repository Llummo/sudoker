

from random import Random

from core.engine.constraint_graph import ConstraintGraph
from core.models.entities.board import Board
from core.models.entities.cell import Cell
from core.models.entities.solve_result import SolveResult


class Solver:
    def __init__(self, use_propagation: bool = True) -> None:
        self._solutions : int = 0
        self._trials : int = 0
        self._max_solutions : int = 2
        self._solution : list[list[int]] | None = None
        self._use_propagation : bool = use_propagation
        self._graph : ConstraintGraph = ConstraintGraph()
        self.rng : Random | None = None
    _solutions: int #Counts how many solutions there are
    _trials : int # Counts the amount of times the solver has attempted to get a solution
    _max_solutions : int # Determines the maximum amount of solutions
    _solution : list[list[int]] | None # Saves a snapshot of the first valid solution
    _use_propagation : bool # True = backtracking + BFS propagation, False = plain backtracking
    _graph : ConstraintGraph # Sudoku as a graph (81 cells, 20 neighbors each), used by the BFS


    # Another wrapper function that returns an actual SolveResult object to the frontend
    def solve(self, board: Board, max_solutions: int = 2, rng: Random | None = None) -> SolveResult:
        # Public entry point used by the Generator
        solutions, solution, trials = self._solve(board, max_solutions, rng)
        return SolveResult(
            solutions_count=solutions,
            trials_count=trials,
            solutions_list=solution,
        )

    def _solve(self, board: Board, max_solutions: int = 2, rng : Random | None= None) -> tuple[int, list[list[int]] | None, int]:
        #backtrack affects self. variables:
        """
            If we dont reset them here, the problem is that when we want to solve another puzzle,
            the values present in self. will already have some defaults and in the next puzzle, there
            would be errors in the algorithm. Therefore, everytime something has to be solved, it's required to
            restart the values
        """
        self._solutions = 0
        self._trials = 0
        self._max_solutions = max_solutions
        self._solution = None
        self.rng = rng

        if self._use_propagation:
            domains = self._initial_domains(board)
            # Givens start the BFS. If they already contradict each other, there's no solution
            singles = [index for index in range(81) if len(domains[index]) == 1]
            if self._graph.propagate(domains, singles):
                self._search(domains)
            return self._solutions, self._solution, self._trials

        working_board = board.clone()
        self._backtrack(working_board)
        return self._solutions, self._solution, self._trials

    # ------------------------------------------------------------------
    # Backtracking + BFS propagation
    # ------------------------------------------------------------------

    def _initial_domains(self, board: Board) -> list[set[int]]:
        # domains[row * 9 + col] = digits that cell can still hold
        domains = []
        for row in board.grid:
            for cell in row:
                if cell.is_empty():
                    domains.append({1, 2, 3, 4, 5, 6, 7, 8, 9})
                else:
                    domains.append({cell.value})
        return domains

    def _search(self, domains: list[set[int]]) -> None:
        if self._solutions >= self._max_solutions:
            return

        index = self._select_best_node(domains)
        if index is None:
            # Every cell has a single digit and the BFS found no conflict: it's a solution
            self._solutions += 1
            if self._solutions == 1:
                self._solution = [[next(iter(domains[row * 9 + col])) for col in range(9)] for row in range(9)]
            return

        for digit in self._digit_order(domains[index]):
            if self._solutions >= self._max_solutions:
                break

            self._trials += 1 # Record the guess, same as the plain backtracking

            # Copy, so undoing the guess is just dropping the copy
            new_domains = [set(domain) for domain in domains]
            new_domains[index] = {digit}

            # BFS from the guessed cell: if it ends in a contradiction, the branch is pruned
            # without going deeper
            if self._graph.propagate(new_domains, [index]):
                self._search(new_domains)

    def _select_best_node(self, domains: list[set[int]]) -> int | None:
        # Same heuristic as _select_best_cell: fewest candidates first,
        # ties broken by the cell with more unsolved neighbors
        best_index = None
        fewest_candidates = 10
        most_neighbors = -1

        for index in range(81):
            size = len(domains[index])
            if size == 1:
                continue # already solved

            unsolved_neighbors = sum(1 for n in self._graph.neighbors[index] if len(domains[n]) > 1)

            if size < fewest_candidates:
                best_index = index
                fewest_candidates = size
                most_neighbors = unsolved_neighbors
            elif size == fewest_candidates and unsolved_neighbors > most_neighbors:
                best_index = index
                most_neighbors = unsolved_neighbors

        return best_index

    """

    Today's seed shuffles the order the solver tries digits in, and each different first try sends it down a different path, so ea      ch day gets its own finished board.

    Basically, trying a different digit first changes the path of the algorithm:
    the neighbors lose a different digit, so their candidates (N) change, MRV picks
    a different next cell, and from there the empty neighbors (X) change too.

    """
    def _digit_order(self, digits: set[int]) -> list[int]:
        order = sorted(digits)
        if self.rng is not None:
            self.rng.shuffle(order)
        return order


    def _backtrack(self, board: Board) -> None:
        if self._solutions >= self._max_solutions:
            return
        cell = self._select_best_cell(board)
        if cell is None:
            # If cell is empty, that means one solution was found
            self._solutions += 1

            # If we found 1 solution
            if self._solutions == 1:
            #Save a snapshot of it
                self._solution = board.to_matrix()
            return

        # Get all legal moves
        candidates = board.get_candidates(cell)

        # If candidates is 0, branch is a dead end
        if len(candidates) == 0:
            return

        # Backtrack section

        # Helps to loop over candidates in a more controlled way:
        """
            Candidates is a set(), iteration over a set is random, so
            if we dont use sorted, the randomness regarding the navigation of the
            candidates set could be too unstable, leading to unprecise results.
        """
        for digit in self._digit_order(candidates):
            # Same condition as before, found 2 or more solutions, break
            if self._solutions >= self._max_solutions:
                break

            cell.value = digit # Try a guess with a number =
            
            self._trials += 1 # Record the attempt
            
            self._backtrack(board) # Pass the modified board to the next backtracking iteration
            
            cell.value = 0 # Erase our guess before trying the next digit, its just like clearing the value



    def _select_best_cell(self, board: Board) -> Cell | None:
        best_cell = None
        fewest_candidates =10
        most_neighbors = -1

        empty_cells = board.get_empty_cells()

        if (len(empty_cells) == 0):
            return None

        for cell in empty_cells:

            candidates = board.get_candidates(cell)

            empty_neighbor_count = board.get_affected_empty_count(cell)
            if (len(candidates) == 0):
                return cell
            
            
            if (len(candidates) < fewest_candidates): 
                best_cell = cell
                fewest_candidates = len(candidates)
                most_neighbors = empty_neighbor_count

                    
            elif empty_neighbor_count > most_neighbors and len(candidates) == fewest_candidates: 
                best_cell = cell
                most_neighbors = empty_neighbor_count
        return best_cell

        
