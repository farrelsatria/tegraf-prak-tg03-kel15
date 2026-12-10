import tkinter as tk

from board import (
    BOARD_SIZE,
    COLUMN_NAMES,
    Position,
    is_inside_board,
    position_to_notation,
)
from solver import SolveResult, find_tour
from verifier import verify_tour


SQUARE_SIZE = 70
MARGIN = 30
BOARD_PIXEL = BOARD_SIZE * SQUARE_SIZE
CANVAS_SIZE = BOARD_PIXEL + 2 * MARGIN
CIRCLE_RADIUS = 14

LIGHT_COLOR = "#f0d9b5"
DARK_COLOR = "#b58863"
START_COLOR = "#f7ec74"
END_COLOR = "#b7e4c7"
LABEL_COLOR = "#444444"
ROUTE_COLOR = "#2a6fdb"
CLOSING_COLOR = "#d62828"
KNIGHT_SYMBOL = "\u265e"
START_HINT = "Klik sebuah kotak untuk memilih kotak awal"
WARNSDORFF_NAME = "Warnsdorff + backtracking"
PLAIN_NAME = "Backtracking biasa"

SPEED_MIN = 1
SPEED_MAX = 30
SPEED_DEFAULT = 10


def position_to_pixel(position: Position) -> tuple[int, int]:
    """Mengubah posisi (row, col) menjadi koordinat piksel sudut kiri atas kotak di canvas"""
    row, col = position
    return MARGIN + col * SQUARE_SIZE, MARGIN + row * SQUARE_SIZE


def position_to_center(position: Position) -> tuple[int, int]:
    """Mengubah posisi (row, col) menjadi koordinat piksel titik tengah kotak di canvas"""
    x, y = position_to_pixel(position)
    return x + SQUARE_SIZE // 2, y + SQUARE_SIZE // 2


def pixel_to_position(x: int, y: int) -> Position | None:
    """Mengubah koordinat piksel klik menjadi posisi (row, col), atau None jika klik di luar papan"""
    col = (x - MARGIN) // SQUARE_SIZE
    row = (y - MARGIN) // SQUARE_SIZE

    if not is_inside_board(row, col):
        return None

    return row, col


def build_result_text(
    start_name: str,
    mode_name: str,
    algorithm_name: str,
    result: SolveResult,
    verify_message: str,
) -> str:
    """Menyusun teks hasil pencarian (kotak awal, mode, algoritma, verifikasi, dan statistik) untuk panel hasil"""
    status_name = "Ditemukan" if result.is_found else "Tidak ditemukan"

    return (
        f"Kotak awal : {start_name}\n"
        f"Mode : {mode_name}\n"
        f"Algoritma : {algorithm_name}\n"
        f"Hasil : {status_name}\n"
        f"Verifikasi : {verify_message}\n"
        f"Backtrack : {result.backtrack_count}\n"
        f"Retry : {result.retry_count}\n"
        f"Waktu : {result.elapsed_ms:.1f} ms"
    )


class KnightTourApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.start: Position | None = None
        self.tour_path: list[Position] = []
        self.shown_steps = 0
        self.is_paused = False
        self.after_id: str | None = None
        self.is_closed_var = tk.BooleanVar(value=False)
        self.use_warnsdorff_var = tk.BooleanVar(value=True)
        self.speed_var = tk.IntVar(value=SPEED_DEFAULT)

        self.canvas = tk.Canvas(
            root,
            width=CANVAS_SIZE,
            height=CANVAS_SIZE,
            bg="white",
            highlightthickness=0,
        )
        self.canvas.pack(side="left")

        self.panel_frame = tk.Frame(root)
        self.panel_frame.pack(side="left", fill="y", padx=12, pady=12)

        self.mode_frame = tk.LabelFrame(self.panel_frame, text="Mode tour", padx=8, pady=4)
        self.mode_frame.pack(fill="x", pady=4)
        tk.Radiobutton(
            self.mode_frame,
            text="Open tour",
            variable=self.is_closed_var,
            value=False,
            command=self.handle_option_change,
        ).pack(anchor="w")
        tk.Radiobutton(
            self.mode_frame,
            text="Closed tour",
            variable=self.is_closed_var,
            value=True,
            command=self.handle_option_change,
        ).pack(anchor="w")

        self.algorithm_frame = tk.LabelFrame(
            self.panel_frame, text="Algoritma", padx=8, pady=4
        )
        self.algorithm_frame.pack(fill="x", pady=4)
        tk.Radiobutton(
            self.algorithm_frame,
            text=WARNSDORFF_NAME,
            variable=self.use_warnsdorff_var,
            value=True,
            command=self.handle_option_change,
        ).pack(anchor="w")
        tk.Radiobutton(
            self.algorithm_frame,
            text=PLAIN_NAME,
            variable=self.use_warnsdorff_var,
            value=False,
            command=self.handle_option_change,
        ).pack(anchor="w")

        self.speed_scale = tk.Scale(
            self.panel_frame,
            from_=SPEED_MIN,
            to=SPEED_MAX,
            orient=tk.HORIZONTAL,
            variable=self.speed_var,
            label="Kecepatan (langkah/detik)",
        )
        self.speed_scale.pack(fill="x", pady=4)

        self.button_frame = tk.Frame(self.panel_frame)
        self.button_frame.pack(fill="x", pady=4)

        self.pause_button = tk.Button(
            self.button_frame,
            text="Jeda",
            width=8,
            state=tk.DISABLED,
            command=self.toggle_pause,
        )
        self.pause_button.pack(side="left", padx=4)

        self.reset_button = tk.Button(
            self.button_frame, text="Reset", width=8, command=self.reset
        )
        self.reset_button.pack(side="left", padx=4)

        self.result_frame = tk.LabelFrame(self.panel_frame, text="Hasil", padx=8, pady=4)
        self.result_frame.pack(fill="x", pady=4)

        self.result_label = tk.Label(
            self.result_frame,
            text=START_HINT,
            font=("Helvetica", 12),
            justify="left",
            anchor="w",
            wraplength=260,
            width=30,
        )
        self.result_label.pack(fill="x")

        self.canvas.bind("<Button-1>", self.handle_click)
        self.draw_board()

    def get_visible_path(self) -> list[Position]:
        """Mengembalikan bagian tour_path yang sudah ditampilkan pada animasi"""
        return self.tour_path[: self.shown_steps]

    def draw_squares(self) -> None:
        """Menggambar 64 kotak papan dengan warna selang-seling, kotak awal dan kotak langkah terakhir yang tampil diberi warna khusus"""
        visible_path = self.get_visible_path()

        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                x, y = position_to_pixel((row, col))
                color = DARK_COLOR if (row + col) % 2 == 1 else LIGHT_COLOR

                if self.start == (row, col):
                    color = START_COLOR
                elif visible_path and visible_path[-1] == (row, col):
                    color = END_COLOR

                self.canvas.create_rectangle(
                    x, y, x + SQUARE_SIZE, y + SQUARE_SIZE, fill=color, outline=""
                )

    def draw_labels(self) -> None:
        """Menggambar label kolom (a-h) di bawah papan dan label baris (1-8) di kiri papan"""
        half_square = SQUARE_SIZE // 2

        for col in range(BOARD_SIZE):
            x, _ = position_to_pixel((0, col))
            self.canvas.create_text(
                x + half_square,
                MARGIN + BOARD_PIXEL + MARGIN // 2,
                text=COLUMN_NAMES[col],
                fill=LABEL_COLOR,
                font=("Helvetica", 12),
            )

        for row in range(BOARD_SIZE):
            _, y = position_to_pixel((row, 0))
            self.canvas.create_text(
                MARGIN // 2,
                y + half_square,
                text=str(BOARD_SIZE - row),
                fill=LABEL_COLOR,
                font=("Helvetica", 12),
            )

    def draw_start_marker(self) -> None:
        """Menggambar simbol kuda di kotak awal jika sudah dipilih dan rute belum ada"""
        if self.start is None or self.shown_steps > 0:
            return

        x, y = position_to_center(self.start)
        self.canvas.create_text(
            x, y, text=KNIGHT_SYMBOL, fill="black", font=("Helvetica", 36)
        )

    def draw_route(self) -> None:
        """Menggambar garis rute antar langkah yang sudah tampil, dan garis putus-putus merah penutup jika closed tour sudah lengkap"""
        visible_path = self.get_visible_path()

        for idx in range(1, len(visible_path)):
            x1, y1 = position_to_center(visible_path[idx - 1])
            x2, y2 = position_to_center(visible_path[idx])
            self.canvas.create_line(x1, y1, x2, y2, fill=ROUTE_COLOR, width=3)

        is_complete = self.shown_steps == len(self.tour_path)

        if self.tour_path and is_complete and self.is_closed_var.get():
            x1, y1 = position_to_center(self.tour_path[-1])
            x2, y2 = position_to_center(self.tour_path[0])
            self.canvas.create_line(
                x1, y1, x2, y2, fill=CLOSING_COLOR, width=3, dash=(6, 4)
            )

    def draw_step_numbers(self) -> None:
        """Menggambar lingkaran putih berisi nomor langkah di tengah setiap kotak yang sudah tampil"""
        for step, position in enumerate(self.get_visible_path(), start=1):
            x, y = position_to_center(position)
            self.canvas.create_oval(
                x - CIRCLE_RADIUS,
                y - CIRCLE_RADIUS,
                x + CIRCLE_RADIUS,
                y + CIRCLE_RADIUS,
                fill="white",
                outline=ROUTE_COLOR,
            )
            self.canvas.create_text(
                x, y, text=str(step), fill="black", font=("Helvetica", 11, "bold")
            )

    def draw_board(self) -> None:
        """Menggambar ulang seluruh papan: kotak, label, penanda kotak awal, rute, dan nomor langkah"""
        self.canvas.delete("all")
        self.draw_squares()
        self.draw_labels()
        self.draw_start_marker()
        self.draw_route()
        self.draw_step_numbers()

    def solve_tour(self) -> None:
        """Mencari tour dari kotak awal sesuai mode dan algoritma yang dipilih, menampilkan hasilnya di panel, lalu memulai animasi"""
        if self.start is None:
            return

        is_closed = self.is_closed_var.get()
        use_warnsdorff = self.use_warnsdorff_var.get()
        mode_name = "Closed tour" if is_closed else "Open tour"
        algorithm_name = WARNSDORFF_NAME if use_warnsdorff else PLAIN_NAME

        self.cancel_animation()
        self.result_label.config(text="Sedang mencari tour...")
        self.root.update_idletasks()

        result = find_tour(self.start, is_closed, use_warnsdorff)
        self.tour_path = result.tour_path
        verify_message = "-"

        if result.is_found:
            verify_message = verify_tour(self.tour_path, is_closed).message

        result_text = build_result_text(
            position_to_notation(self.start),
            mode_name,
            algorithm_name,
            result,
            verify_message,
        )
        self.result_label.config(text=result_text)
        self.start_animation()

    def cancel_animation(self) -> None:
        """Membatalkan langkah animasi yang sudah dijadwalkan, jika ada"""
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def update_controls(self) -> None:
        """Mengaktifkan tombol jeda hanya saat animasi sedang berjalan atau dijeda"""
        is_animating = 0 < self.shown_steps < len(self.tour_path)
        self.pause_button.config(state=tk.NORMAL if is_animating else tk.DISABLED)
        self.pause_button.config(text="Lanjut" if self.is_paused else "Jeda")

    def schedule_next_step(self) -> None:
        """Menjadwalkan langkah animasi berikutnya sesuai kecepatan slider, jika rute belum selesai ditampilkan"""
        if self.shown_steps < len(self.tour_path):
            delay_ms = 1000 // self.speed_var.get()
            self.after_id = self.root.after(delay_ms, self.animate_step)

        self.update_controls()

    def animate_step(self) -> None:
        """Menampilkan satu langkah berikutnya pada papan lalu menjadwalkan langkah selanjutnya"""
        self.after_id = None
        self.shown_steps += 1
        self.draw_board()
        self.schedule_next_step()

    def start_animation(self) -> None:
        """Memulai animasi dari langkah pertama pada tour_path yang baru"""
        self.cancel_animation()
        self.is_paused = False
        self.shown_steps = min(1, len(self.tour_path))
        self.draw_board()
        self.schedule_next_step()

    def toggle_pause(self) -> None:
        """Menjeda animasi jika sedang berjalan, atau melanjutkannya jika sedang dijeda"""
        if self.is_paused:
            self.is_paused = False
            self.schedule_next_step()
        else:
            self.is_paused = True
            self.cancel_animation()
            self.update_controls()

    def reset(self) -> None:
        """Mengembalikan program ke keadaan awal: membatalkan animasi, menghapus kotak awal dan rute, lalu menggambar ulang papan"""
        self.cancel_animation()
        self.start = None
        self.tour_path = []
        self.shown_steps = 0
        self.is_paused = False
        self.result_label.config(text=START_HINT)
        self.draw_board()
        self.update_controls()

    def handle_click(self, event: tk.Event) -> None:
        """Menangani klik mouse: menyimpan kotak yang diklik sebagai kotak awal lalu mencari tour"""
        position = pixel_to_position(event.x, event.y)

        if position is None:
            return

        self.start = position
        self.solve_tour()

    def handle_option_change(self) -> None:
        """Menangani perubahan pilihan mode atau algoritma: mencari ulang tour dari kotak awal yang sama"""
        self.solve_tour()