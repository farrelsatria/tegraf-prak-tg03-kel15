BOARD_SIZE = 8
COLUMN_NAMES = "abcdefgh"
KNIGHT_MOVES = [
    (-2, -1),
    (-2, 1),
    (-1, -2),
    (-1, 2),
    (1, -2),
    (1, 2),
    (2, -1),
    (2, 1),
]


Position = tuple[int, int]


def is_inside_board(row: int, col: int) -> bool:
    """Mengecek apakah posisi berada di dalam papan catur"""
    return 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE


def position_to_notation(position: Position) -> str:
    """Mengubah koordinat posisi (7, 0) menjadi notasi catur (a1)"""
    row, col = position
    return f"{COLUMN_NAMES[col]}{BOARD_SIZE - row}"


def notation_to_position(notation: str) -> Position:
    """Mengubah notasi catur (a1) menjadi koordinat (7, 0)"""
    col = COLUMN_NAMES.index(notation[0])
    row = BOARD_SIZE - int(notation[1:])
    return row, col


def create_board() -> list[list[int]]:
    """Membuat papan catur berukuran 8 x 8, nilai 0 berarti kotak belum dikunjungi"""
    return [[0] * BOARD_SIZE for _ in range(BOARD_SIZE)]


def print_board(board: list[list[int]])-> None:
    """Mencetak papan catur ke terminal"""
    for row in board:
        print(" ".join(f"{value:2}" for value in row))


def get_knight_moves(position: Position, board: list[list[int]]) -> list[Position]:
    """Mengembalikan semua kotak tujuan yang sah dari position, yaitu masih di dalam papan dan belum dikunjungi"""
    row, col = position
    move_list: list[Position] = []

    for d_row, d_col in KNIGHT_MOVES:
        new_row = row + d_row
        new_col = col + d_col

        if is_inside_board(new_row, new_col) and board[new_row][new_col] == 0:
            move_list.append((new_row, new_col))

    return move_list


def count_onward_moves(position: Position, board: list[list[int]]) -> int:
    """Menghitung jumlah lompatan lanjutan dari position, dipakai sebagai nilai Warnsdorff"""
    return len(get_knight_moves(position, board))


def is_knight_move(start: Position, end: Position) -> bool:
    """Mengecek apakah end dapat dicapai dari start dengan tepat satu lompatan kuda"""
    d_row = abs(start[0] - end[0])
    d_col = abs(start[1] - end[1])
    return (d_row, d_col) in ((1, 2), (2, 1))

