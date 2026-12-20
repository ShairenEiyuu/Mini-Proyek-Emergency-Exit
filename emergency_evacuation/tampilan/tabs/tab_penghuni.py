"""Tab Penghuni: daftarkan dan pindahkan penghuni."""
from tkinter import ttk


class TabPenghuniMixin:
    def buat_tab_penghuni(self):
        tab = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(tab, text="Penghuni")

        f = ttk.LabelFrame(tab, text="Daftarkan penghuni", padding=6)
        f.pack(fill="x")

        ttk.Label(f, text="ID").grid(row=0, column=0, sticky="w")
        self.ent_id_penghuni = ttk.Entry(f, width=10)
        self.ent_id_penghuni.grid(row=0, column=1, padx=4, pady=2)

        ttk.Label(f, text="Nama").grid(row=0, column=2, sticky="w")
        self.ent_nama_penghuni = ttk.Entry(f, width=16)
        self.ent_nama_penghuni.grid(row=0, column=3, padx=4, pady=2)

        ttk.Label(f, text="Ruangan awal").grid(row=1, column=0, sticky="w")
        self.cb_ruang_awal = self.buat_combo(f, 10)
        self.cb_ruang_awal.grid(row=1, column=1, padx=4, pady=2)

        ttk.Button(
            f, text="Daftarkan", command=self.daftar_penghuni
        ).grid(row=1, column=3, sticky="e", padx=4)

        frame_tabel, self.tree_penghuni = self.buat_tabel(
            tab,
            [("id", "ID"), ("nama", "Nama"),
             ("lokasi", "Lokasi"), ("status", "Status")],
            [60, 110, 80, 130], tinggi=11
        )
        frame_tabel.pack(fill="both", expand=True, pady=6)

        p = ttk.LabelFrame(tab, text="Pindahkan penghuni terpilih", padding=6)
        p.pack(fill="x")

        ttk.Label(p, text="Ke ruangan").pack(side="left")
        self.cb_ruang_baru = self.buat_combo(p, 12)
        self.cb_ruang_baru.pack(side="left", padx=6)
        ttk.Button(
            p, text="Pindahkan", command=self.pindah_penghuni
        ).pack(side="left")

    def daftar_penghuni(self):
        if self.terkunci():
            return

        ok, pesan = self.manager.add_occupant(
            self.ent_id_penghuni.get(),
            self.ent_nama_penghuni.get(),
            self.cb_ruang_awal.get(),
        )

        if not ok:
            self.peringatan(pesan)
            return

        self.ent_id_penghuni.delete(0, "end")
        self.ent_nama_penghuni.delete(0, "end")
        self.set_status(pesan)
        self.refresh_semua()

    def pindah_penghuni(self):
        if self.terkunci():
            return

        occupant_id = self.terpilih(self.tree_penghuni)

        if occupant_id is None:
            self.peringatan("Pilih penghuni di tabel dulu.")
            return

        orang = self.manager.get_occupant(occupant_id)

        if orang is not None and orang["status"] == "Sudah Dievakuasi":
            self.peringatan(
                "Penghuni sudah dievakuasi, lokasi tidak dapat diubah."
            )
            return

        ok, pesan = self.manager.update_occupant_location(
            occupant_id, self.cb_ruang_baru.get()
        )

        if not ok:
            self.peringatan(pesan)
            return

        self.set_status(pesan)
        self.refresh_semua()
