from dataclasses import dataclass

from board import (
    BOARD_SIZE,
    Position,
    is_inside_board,
    is_knight_move,
    notation_to_position,
)


@dataclass
class VerifyResult:
    is_valid: bool
    message: str


def verify_tour(tour_path: list[Position], is_closed: bool) -> VerifyResult:
    """Memeriksa apakah tour_path adalah Hamilton path yang sah, dan Hamilton cycle jika is_closed bernilai True"""
    total_squares = BOARD_SIZE * BOARD_SIZE

    if len(tour_path) != total_squares:
        return VerifyResult(False, f"Jumlah kotak {len(tour_path)}, seharusnya {total_squares}")

    if len(set(tour_path)) != total_squares:
        return VerifyResult(False, "Ada kotak yang dikunjungi lebih dari satu kali")

    for idx in range(1, total_squares):
        if not is_knight_move(tour_path[idx - 1], tour_path[idx]):
            return VerifyResult(False, f"Langkah ke-{idx} ke langkah ke-{idx + 1} bukan lompatan kuda")

    if is_closed and not is_knight_move(tour_path[-1], tour_path[0]):
        return VerifyResult(False, "Kotak terakhir tidak tidak menyerang kotak awal")

    return VerifyResult(True, "Tour valid")