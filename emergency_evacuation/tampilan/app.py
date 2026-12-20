"""Jendela utama: menyusun layout dan menggabungkan semua tab."""
import os
import tkinter as tk
from tkinter import ttk, messagebox

from gedung import BuildingManager
from gedung.peta_default import load_default_map, load_sample_occupants
from gedung.penyimpanan import DATA_FILE, save_data, load_data
from struktur import Graph, EvacuationLog

from .theme import POSISI_DEFAULT
from .helper_widget import HelperWidgetMixin
from .tabs import (
    TabBangunanMixin,
    TabPenghuniMixin,
    TabJalurMixin,
    TabSimulasiMixin,
    TabRekapMixin,
    TabStrukturMixin,
)
from .denah import DenahMixin


class AplikasiEvakuasi(
    tk.Tk,
    HelperWidgetMixin,
    TabBangunanMixin,
    TabPenghuniMixin,
    TabJalurMixin,
    TabSimulasiMixin,
    TabRekapMixin,
    TabStrukturMixin,
    DenahMixin,
):
    def __init__(self):
        super().__init__()
        self.title("Emergency Evacuation Simulator")
        self.geometry("1290x660")
        self.minsize(1150, 620)

        # Struktur data dari project
        self.manager = BuildingManager()
        self.graph = Graph()
        self.log = EvacuationLog()

        # State GUI
        self.posisi = dict(POSISI_DEFAULT)
        self.ada_perubahan = False

        # Muat data tersimpan; kalau belum ada, pakai denah bawaan
        berhasil, posisi_tersimpan = load_data(
            self.manager, self.graph, self.log
        )

        if berhasil:
            self.posisi.update(posisi_tersimpan)
        else:
            load_default_map(self.manager, self.graph)
            load_sample_occupants(self.manager)

        self.rute_sorot = []
        self.sedang_simulasi = False
        self.antrean = None
        self.daftar_combo = []

        self.buat_layout()
        self.refresh_semua()

        # Memuat data awal bukan "perubahan"
        self.ada_perubahan = False
        self.perbarui_label_simpan()

        if not berhasil and os.path.exists(DATA_FILE):
            self.set_status(
                "File data tersimpan tidak bisa dibaca, "
                "memakai denah bawaan."
            )

        self.protocol("WM_DELETE_WINDOW", self.tutup_aplikasi)

    # ------------------------------------------------------------
    # LAYOUT
    # ------------------------------------------------------------
    def buat_layout(self):
        self.status_var = tk.StringVar(value="Siap.")
        ttk.Label(
            self, textvariable=self.status_var,
            anchor="w", relief="sunken", padding=(6, 2)
        ).pack(side="bottom", fill="x")

        kiri = ttk.Frame(self)
        kiri.pack(side="left", fill="both", expand=True, padx=8, pady=8)

        self.canvas = tk.Canvas(
            kiri, width=700, height=530, bg="white",
            highlightthickness=1, highlightbackground="#cbd5e1"
        )
        self.canvas.pack(fill="both", expand=True)

        kanan = ttk.Frame(self)
        kanan.pack(side="right", fill="y", padx=(0, 8), pady=8)

        bar = ttk.Frame(kanan)
        bar.pack(fill="x", pady=(0, 6))
        ttk.Button(
            bar, text="Simpan Perubahan", command=self.simpan_data
        ).pack(side="left")
        self.lbl_simpan = ttk.Label(bar, text="", foreground="#64748b")
        self.lbl_simpan.pack(side="left", padx=8)

        self.notebook = ttk.Notebook(kanan, width=520)
        self.notebook.pack(fill="both", expand=True)

        self.buat_tab_bangunan()
        self.buat_tab_penghuni()
        self.buat_tab_jalur()
        self.buat_tab_simulasi()
        self.buat_tab_rekap()
        self.buat_tab_struktur()

    # ------------------------------------------------------------
    # REFRESH
    # ------------------------------------------------------------
    def isi_tabel_ruangan(self):
        pilih = self.terpilih(self.tree_ruangan)
        self.tree_ruangan.delete(*self.tree_ruangan.get_children())

        for r in self.manager.list_rooms():
            self.tree_ruangan.insert(
                "", "end", iid=r["id"],
                values=(
                    r["id"], r["nama"], r["jenis"],
                    r.get("lantai", "-"),
                    "Aktif" if r["aktif"] else "Tertutup"
                )
            )

        if pilih is not None and self.tree_ruangan.exists(pilih):
            self.tree_ruangan.selection_set(pilih)

    def isi_tabel_penghuni(self):
        pilih = self.terpilih(self.tree_penghuni)
        self.tree_penghuni.delete(*self.tree_penghuni.get_children())

        for p in self.manager.list_occupants():
            self.tree_penghuni.insert(
                "", "end", iid=p["id"],
                values=(
                    p["id"], p["nama"],
                    p["ruangan_sekarang"], p["status"]
                )
            )

        if pilih is not None and self.tree_penghuni.exists(pilih):
            self.tree_penghuni.selection_set(pilih)

    def isi_combo(self):
        ids = [r["id"] for r in self.manager.list_rooms()]

        for combo in self.daftar_combo:
            combo["values"] = ids
            if combo.get() not in ids:
                combo.set("")

    # ------------------------------------------------------------
    # SIMPAN / KELUAR
    # ------------------------------------------------------------
    def perbarui_label_simpan(self):
        if self.ada_perubahan:
            self.lbl_simpan.configure(
                text="Ada perubahan belum disimpan", foreground="#b45309"
            )
        else:
            self.lbl_simpan.configure(
                text="Semua tersimpan", foreground="#15803d"
            )

    def simpan_data(self):
        if self.terkunci():
            return False

        ok, pesan = save_data(
            self.manager, self.graph, self.log, self.posisi
        )

        if ok:
            self.ada_perubahan = False
            self.perbarui_label_simpan()
            self.set_status(pesan)
        else:
            self.peringatan(pesan)

        return ok

    def tutup_aplikasi(self):
        if self.terkunci():
            return

        if self.ada_perubahan:
            jawab = messagebox.askyesnocancel(
                "Keluar",
                "Ada perubahan yang belum disimpan.\n"
                "Simpan sebelum keluar?",
                parent=self
            )

            if jawab is None:
                return

            if jawab and not self.simpan_data():
                return

        self.destroy()

    def refresh_semua(self):
        self.ada_perubahan = True
        self.isi_combo()
        self.isi_tabel_ruangan()
        self.isi_tabel_penghuni()
        self.refresh_struktur()
        self.refresh_rekap()
        self.gambar_denah()
        self.perbarui_label_simpan()
