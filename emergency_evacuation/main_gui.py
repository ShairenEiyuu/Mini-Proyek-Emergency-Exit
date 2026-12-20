"""Emergency Evacuation Simulator (versi GUI Tkinter).

Jalankan: python main_gui.py (versi terminal tetap: python main.py)"""

import sys

try:
    import tkinter  # noqa: F401
except ImportError:
    sys.exit("Tkinter tidak tersedia. Linux: sudo apt install python3-tk "
             "(Windows/macOS: pasang Python dari python.org). "
             "Atau pakai: python main.py")

from tampilan.app import AplikasiEvakuasi


def main():
    AplikasiEvakuasi().mainloop()


if __name__ == "__main__":
    main()
