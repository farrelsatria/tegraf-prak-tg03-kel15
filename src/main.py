import tkinter as tk

from gui import KnightTourApp


def main() -> None:
    """Menjalankan jendela utama program The Knight's Tour"""
    root = tk.Tk()
    root.title("The Knight's Tour - Kelompok 15")
    root.resizable(False, False)

    KnightTourApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()