from core.engine.constraint_graph import ConstraintGraph
from core.engine.difficulty_grader import DifficultyGrader
from core.engine.generator import Generator
from core.engine.solver import Solver
from core.engine.tests.solver.board_complete_test import build_board
from core.models.types.difficulty import Difficulty


def to_matrix(digits: str) -> list[list[int]]:
    return [[int(digits[row * 9 + col]) for col in range(9)] for row in range(9)]


EASY = to_matrix(
    "530070000600195000098000060800060003400803001700020006060000280000419005000080079"
)
EASY_SOLUTION = to_matrix(
    "534678912672195348198342567859761423426853791713924856961537284287419635345286179"
)

# "World's hardest sudoku" (Arto Inkala)
HARD = to_matrix(
    "800000000003600000070090200050007000000045700000100030001000068008500010090000400"
)
HARD_SOLUTION = to_matrix(
    "812753649943682175675491283154237896369845721287169534521974368438526917796318452"
)


def is_valid_solution(grid: list[list[int]]) -> bool:
    digits = set(range(1, 10))
    rows = [set(row) for row in grid]
    cols = [{grid[r][c] for r in range(9)} for c in range(9)]
    boxes = [
        {grid[r][c] for r in range(br, br + 3) for c in range(bc, bc + 3)}
        for br in (0, 3, 6)
        for bc in (0, 3, 6)
    ]
    return all(group == digits for group in rows + cols + boxes)


# ---------------------------------------------------------------- graph

def test_graph_has_81_nodes_with_20_neighbors_each():
    graph = ConstraintGraph()
    assert len(graph.neighbors) == 81
    for index, neighbors in enumerate(graph.neighbors):
        assert len(neighbors) == 20
        assert index not in neighbors
        for n in neighbors:
            assert index in graph.neighbors[n]  # edges go both ways


def test_graph_neighbors_of_first_cell():
    graph = ConstraintGraph()
    expected = set(range(1, 9)) | {9 * r for r in range(1, 9)} | {10, 11, 19, 20}
    assert set(graph.neighbors[0]) == expected


def test_propagate_removes_value_from_neighbors_and_chains():
    graph = ConstraintGraph()
    domains = [{1, 2, 3, 4, 5, 6, 7, 8, 9} for _ in range(81)]
    domains[0] = {5}
    domains[1] = {5, 7}  # once 5 is removed, cell 1 must be 7 -> chain to its neighbors

    assert graph.propagate(domains, [0])
    assert domains[1] == {7}
    assert 5 not in domains[80 - 8]  # cell (8,0) shares column 0
    assert 7 not in domains[8]       # cell (0,8) got 7 removed by the chain from cell 1
    assert domains[80] == {1, 2, 3, 4, 5, 6, 7, 8, 9}  # (8,8) is not a neighbor of either


def test_propagate_detects_contradiction():
    graph = ConstraintGraph()
    domains = [{1, 2, 3, 4, 5, 6, 7, 8, 9} for _ in range(81)]
    domains[0] = {5}
    domains[1] = {5}  # two 5 in the same row

    assert not graph.propagate(domains, [0])


# ---------------------------------------------------------------- solver

def test_easy_puzzle_is_solved_without_guessing():
    result = Solver().solve(build_board(EASY), max_solutions=2)
    assert result.solutions_count == 1
    assert result.solutions_list == EASY_SOLUTION
    assert result.trials_count == 0  # BFS alone fills every cell


def test_hard_puzzle_is_solved_correctly():
    result = Solver().solve(build_board(HARD), max_solutions=2)
    assert result.solutions_count == 1
    assert result.solutions_list == HARD_SOLUTION


def test_propagation_needs_fewer_trials_than_plain_backtracking():
    for puzzle in (EASY, HARD):
        plain = Solver(use_propagation=False).solve(build_board(puzzle), max_solutions=2)
        bfs = Solver().solve(build_board(puzzle), max_solutions=2)
        assert bfs.solutions_count == plain.solutions_count
        assert bfs.solutions_list == plain.solutions_list
        assert bfs.trials_count < plain.trials_count


def test_empty_board_has_multiple_solutions():
    empty = [[0] * 9 for _ in range(9)]
    result = Solver().solve(build_board(empty), max_solutions=2)
    assert result.solutions_count == 2
    assert is_valid_solution(result.solutions_list)


def test_conflicting_givens_have_no_solution():
    broken = [row[:] for row in EASY]
    broken[0][2] = 5  # row 0 already has a 5
    result = Solver().solve(build_board(broken), max_solutions=2)
    assert result.solutions_count == 0
    assert result.solutions_list is None


def test_solve_does_not_modify_the_board():
    board = build_board(HARD)
    Solver().solve(board, max_solutions=2)
    assert board.to_matrix() == HARD


def test_solver_can_be_reused():
    solver = Solver()
    first = solver.solve(build_board(HARD), max_solutions=2)
    second = solver.solve(build_board(HARD), max_solutions=2)
    assert first == second


# ---------------------------------------------------------------- generator

def test_generator_builds_unique_valid_puzzles():
    generator = Generator(Solver(), DifficultyGrader(Difficulty.MEDIUM), max_attempts=1)
    plain = Solver(use_propagation=False)

    for date in ("2026-11-28", "2026-11-29", "2026-12-01"):
        puzzle = generator.generate_daily(date, Difficulty.MEDIUM)

        assert is_valid_solution(puzzle.solution_grid)
        for r in range(9):
            for c in range(9):
                value = puzzle.initial_grid[r][c]
                assert value == 0 or value == puzzle.solution_grid[r][c]

        # Checked with the plain backtracking too, so both solvers agree
        check = plain.solve(build_board(puzzle.initial_grid), max_solutions=2)
        assert check.solutions_count == 1
        assert check.solutions_list == puzzle.solution_grid


def test_generator_is_deterministic_per_date():
    generator = Generator(Solver(), DifficultyGrader(Difficulty.MEDIUM), max_attempts=1)
    first = generator.generate_daily("2026-11-29", Difficulty.MEDIUM)
    second = generator.generate_daily("2026-11-29", Difficulty.MEDIUM)
    assert first == second


if __name__ == "__main__":
    tests = [(name, fn) for name, fn in globals().items() if name.startswith("test_")]
    for name, fn in tests:
        fn()
        print("passed", name)
    print(f"{len(tests)} tests passed")
