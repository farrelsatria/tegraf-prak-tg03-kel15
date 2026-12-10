import random
import time
from dataclasses import dataclass, field

from board import (
    BOARD_SIZE,
    Position,
    count_onward_moves,
    create_board,
    get_knight_moves,
    is_knight_move,
)


BACKTRACK_LIMIT = 1000
MAX_RETRY = 100
PLAIN_BACKTRACK_LIMIT = 500000


@dataclass
class SolveResult:
    is_found: bool
    tour_path: list[Position] = field(default_factory=list)
    backtrack_count: int = 0
    retry_count: int = 0
    elapsed_ms: float = 0.0


def sort_moves_warnsdorff(
        move_list: list[Position],
        board: list[list[int]]
) -> list[Position]:
    """Mengurutkan move_list dari kotak dengan lompatan lanjutan paling sedikit"""
    shuffled_list = move_list.copy()
    random.shuffle(shuffled_list)
    return sorted(shuffled_list, key=lambda move: count_onward_moves(move, board))


def order_moves(
        move_list: list[Position],
        board: list[list[int]],
        use_warnsdorff: bool
) -> list[Position]:
    """Menentukan urutan lompatan yang dicoba, urutan Warnsdorff, atau urutan asli jika backtracking biasa"""
    if use_warnsdorff:
        return sort_moves_warnsdorff(move_list, board)

    return move_list


def search_tour(
        start: Position,
        is_closed: bool,
        use_warnsdorff: bool,
        backtrack_limit: int
) -> SolveResult:
    """Mencari open tour dari start dengan backtracking yang urutan lompatannya diatur aturan warnsdorff"""
    board = create_board()
    total_squares = BOARD_SIZE * BOARD_SIZE
    tour_path: list[Position] = [start]
    backtrack_count = 0

    board[start[0]][start[1]] = 1

    def dfs(position: Position) -> bool:
        nonlocal backtrack_count

        if len(tour_path) == total_squares:
            return not is_closed or is_knight_move(position, start)

        move_list = order_moves(
            get_knight_moves(position, board), board, use_warnsdorff
        )

        for move in move_list:
            if backtrack_count >= backtrack_limit:
                return False
            
            board[move[0]][move[1]] = len(tour_path) + 1
            tour_path.append(move)

            if dfs(move):
                return True

            tour_path.pop()
            board[move[0]][move[1]] = 0
            backtrack_count += 1

        return False

    is_found = dfs(start)

    if not is_found:
        return SolveResult(False, [], backtrack_count)

    return SolveResult(True, tour_path, backtrack_count)


def find_tour(start: Position, is_closed: bool, use_warnsdorff: bool = True) -> SolveResult:
    """Mencari open tour atau closed tour dari start, mengulang percobaan dengan tie-breaker acak baru atau sampai MAX_RETRY"""
    time_start = time.perf_counter()
    backtrack_total = 0

    if use_warnsdorff:
        backtrack_limit = BACKTRACK_LIMIT
        max_retry = MAX_RETRY
    else:
        backtrack_limit = PLAIN_BACKTRACK_LIMIT
        max_retry = 0

    result = SolveResult(False)

    for retry_count in range(max_retry + 1):
        result = search_tour(start, is_closed, use_warnsdorff, backtrack_limit)
        backtrack_total += result.backtrack_count

        if result.is_found:
            break

    elapsed_ms = (time.perf_counter() - time_start) * 1000
    return SolveResult(result.is_found, result.tour_path, backtrack_total, retry_count, elapsed_ms)


def tour_to_board(tour_path: list[Position]) -> list[list[int]]:
    """Mengubah tour_path menjadi papan catur yang tiap kotaknya berisi nomor langkah"""
    board = create_board()

    for step, (row, col) in enumerate(tour_path, start=1):
        board[row][col] = step

    return board

