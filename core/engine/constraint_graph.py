from collections import deque


class ConstraintGraph:
    """Sudoku seen as a graph.

    - Node: one cell, numbered 0..80 (index = row * 9 + col).
    - Edge: two cells that share a row, a column or a box (they can't hold the same digit).

    Every node has exactly 20 neighbors (8 in its row + 8 in its column + 4 more in its box),
    so the graph has 81 nodes and 810 edges.
    """

    def __init__(self) -> None:
        # Adjacency list, built only once
        self.neighbors: list[list[int]] = [self._build_neighbors(index) for index in range(81)]

    @staticmethod
    def _build_neighbors(index: int) -> list[int]:
        row, col = divmod(index, 9)
        box_row, box_col = 3 * (row // 3), 3 * (col // 3)

        # A set avoids counting twice a cell that is in the same row/col AND in the same box
        found = set()
        for k in range(9):
            found.add(row * 9 + k)   # same row
            found.add(k * 9 + col)   # same column
        for r in range(box_row, box_row + 3):
            for c in range(box_col, box_col + 3):
                found.add(r * 9 + c)  # same box

        found.discard(index)  # a cell is not its own neighbor
        return sorted(found)

    def propagate(self, domains: list[set[int]], start: list[int]) -> bool:
        """BFS over the graph that removes candidates which are no longer possible.

        domains[i] = digits that cell i can still hold (it is modified in place).
        start      = cells that just got a single digit (a value placed or a given).

        When a cell is left with one digit, that digit is removed from its 20 neighbors.
        If a neighbor is left with one digit, it is "solved" too and goes into the queue
        (domino effect). If a neighbor is left with no digits, the board is impossible.

        Returns False when a contradiction is found, so the backtracking can drop the branch.
        """
        queue = deque(start)

        while queue:
            node = queue.popleft()
            value = next(iter(domains[node]))  # node has a single digit

            for neighbor in self.neighbors[node]:
                if value not in domains[neighbor]:
                    continue

                domains[neighbor].discard(value)

                if len(domains[neighbor]) == 0:
                    # Dead end: this neighbor can't hold any digit
                    return False

                if len(domains[neighbor]) == 1:
                    # Neighbor is now solved, its own neighbors must be updated
                    queue.append(neighbor)

        return True
