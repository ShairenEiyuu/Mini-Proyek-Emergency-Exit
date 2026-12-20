"""Tab Bangunan: tambah/hapus lokasi, status lokasi, dan jalur."""
from tkinter import ttk, messagebox

from main import sinkron_status_ruangan, hapus_lokasi
from ..theme import JENIS, LANTAI_PILIHAN


class TabBangunanMixin:
    def buat_tab_bangunan(self):
        tab = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(tab, text="Bangunan")

        # Tambah lokasi
        f = ttk.LabelFrame(tab, text="Tambah lokasi", padding=6)
        f.pack(fill="x")

        ttk.Label(f, text="ID").grid(row=0, column=0, sticky="w")
        self.ent_id_lokasi = ttk.Entry(f, width=12)
        self.ent_id_lokasi.grid(row=0, column=1, padx=4, pady=2)

        ttk.Label(f, text="Nama").grid(row=0, column=2, sticky="w")
        self.ent_nama_lokasi = ttk.Entry(f, width=18)
        self.ent_nama_lokasi.grid(row=0, column=3, padx=4, pady=2)

        ttk.Label(f, text="Jenis").grid(row=1, column=0, sticky="w")
        self.cb_jenis = ttk.Combobox(
            f, values=JENIS, width=12, state="readonly"
        )
        self.cb_jenis.current(0)
        self.cb_jenis.grid(row=1, column=1, padx=4, pady=2)

        ttk.Label(f, text="Lantai").grid(row=1, column=2, sticky="w")
        self.cb_lantai = ttk.Combobox(
            f, values=LANTAI_PILIHAN, width=12, state="readonly"
        )
        self.cb_lantai.current(0)
        self.cb_lantai.grid(row=1, column=3, sticky="w", padx=4, pady=2)

        ttk.Button(
            f, text="Tambah", command=self.tambah_lokasi
        ).grid(row=2, column=3, sticky="e", padx=4, pady=(2, 0))

        # Tabel ruangan + tombol status
        frame_tabel, self.tree_ruangan = self.buat_tabel(
            tab,
            [("id", "ID"), ("nama", "Nama"), ("jenis", "Jenis"),
             ("lantai", "Lantai"), ("status", "Status")],
            [60, 130, 90, 70, 70], tinggi=7
        )
        frame_tabel.pack(fill="both", expand=True, pady=6)

        aksi = ttk.Frame(tab)
        aksi.pack(fill="x")
        ttk.Button(
            aksi, text="Aktifkan / Tutup lokasi terpilih",
            command=self.toggle_lokasi
        ).pack(side="left", fill="x", expand=True, padx=(0, 3))
        ttk.Button(
            aksi, text="Hapus lokasi terpilih",
            command=self.hapus_lokasi_terpilih
        ).pack(side="left", fill="x", expand=True, padx=(3, 0))

        # Koneksi
        k = ttk.LabelFrame(tab, text="Jalur antar lokasi", padding=6)
        k.pack(fill="x", pady=(8, 0))

        ttk.Label(k, text="Lokasi 1").grid(row=0, column=0, sticky="w")
        self.cb_a = self.buat_combo(k)
        self.cb_a.grid(row=0, column=1, padx=4, pady=2)

        ttk.Label(k, text="Lokasi 2").grid(row=0, column=2, sticky="w")
        self.cb_b = self.buat_combo(k)
        self.cb_b.grid(row=0, column=3, padx=4, pady=2)

        tombol = ttk.Frame(k)
        tombol.grid(row=1, column=0, columnspan=4, pady=(4, 0))
        ttk.Button(
            tombol, text="Hubungkan", command=self.hubungkan
        ).pack(side="left", padx=2)
        ttk.Button(
            tombol, text="Tutup jalur", command=self.tutup_jalur
        ).pack(side="left", padx=2)
        ttk.Button(
            tombol, text="Buka jalur", command=self.buka_jalur
        ).pack(side="left", padx=2)

    def tambah_lokasi(self):
        if self.terkunci():
            return

        room_id = self.ent_id_lokasi.get().strip().upper()
        nama = self.ent_nama_lokasi.get().strip()
        jenis = self.cb_jenis.get()
        lantai = self.cb_lantai.get()

        ok, pesan = self.manager.add_room(
            room_id, nama, jenis, lantai
        )

        if not ok:
            self.peringatan(pesan)
            return

        self.graph.add_node(room_id, nama, jenis)
        self.ent_id_lokasi.delete(0, "end")
        self.ent_nama_lokasi.delete(0, "end")
        self.set_status(pesan)
        self.refresh_semua()

    def toggle_lokasi(self):
        if self.terkunci():
            return

        room_id = self.terpilih(self.tree_ruangan)

        if room_id is None:
            self.peringatan("Pilih lokasi di tabel dulu.")
            return

        aktif_baru = not self.manager.rooms_by_id[room_id]["aktif"]
        ok, pesan = self.manager.set_room_active(room_id, aktif_baru)

        if not ok:
            self.peringatan(pesan)
            return

        sinkron_status_ruangan(
            self.manager, self.graph, room_id, aktif_baru
        )
        kata = "dibuka" if aktif_baru else "ditutup"
        self.set_status(f"{room_id} {kata}.")
        self.rute_sorot = []
        self.refresh_semua()

    def hapus_lokasi_terpilih(self):
        if self.terkunci():
            return

        room_id = self.terpilih(self.tree_ruangan)

        if room_id is None:
            self.peringatan("Pilih lokasi di tabel dulu.")
            return

        nama = self.manager.rooms_by_id[room_id]["nama"]
        terkait = self.manager.occupants_related(room_id)

        if terkait:
            daftar = ", ".join(o["nama"] for o in terkait)
            tanya = (
                f"Lokasi {room_id} ({nama}) terkait dengan "
                f"{len(terkait)} penghuni: {daftar}.\n\n"
                "Hapus lokasi beserta penghuninya?"
            )
        else:
            tanya = (
                f"Hapus lokasi {room_id} ({nama}) "
                "beserta semua jalurnya?"
            )

        if not messagebox.askyesno("Hapus lokasi", tanya, parent=self):
            return

        ok, pesan = hapus_lokasi(
            self.manager, self.graph, room_id,
            hapus_penghuni=bool(terkait)
        )

        if not ok:
            self.peringatan(pesan)
            return

        self.posisi.pop(room_id, None)
        self.rute_sorot = []
        self.set_teks(
            self.teks_jalur,
            "Pilih lokasi awal lalu klik Cari Jalur.\n"
            "Rute terpendek akan disorot hijau di denah."
        )
        self.set_status(pesan)
        self.refresh_semua()

    def ambil_pasangan(self):
        a = self.cb_a.get().strip().upper()
        b = self.cb_b.get().strip().upper()

        if not a or not b:
            self.peringatan("Pilih kedua lokasi dulu.")
            return None

        if a == b:
            self.peringatan("Dua lokasi harus berbeda.")
            return None

        return a, b

    def hubungkan(self):
        if self.terkunci():
            return

        pasangan = self.ambil_pasangan()
        if pasangan is None:
            return

        if self.graph.add_edge(*pasangan):
            self.set_status("Koneksi berhasil dibuat.")
            self.refresh_semua()
        else:
            self.peringatan("Salah satu lokasi tidak ditemukan.")

    def tutup_jalur(self):
        if self.terkunci():
            return

        pasangan = self.ambil_pasangan()
        if pasangan is None:
            return

        if self.graph.close_edge(*pasangan):
            self.set_status("Jalur ditutup.")
            self.rute_sorot = []
            self.refresh_semua()
        else:
            self.peringatan("Jalur tidak ditemukan.")

    def buka_jalur(self):
        if self.terkunci():
            return

        pasangan = self.ambil_pasangan()
        if pasangan is None:
            return

        if self.graph.open_edge(*pasangan):
            self.set_status("Jalur dibuka kembali.")
            self.rute_sorot = []
            self.refresh_semua()
        else:
            self.peringatan("Jalur tidak sedang ditutup / tidak ditemukan.")
