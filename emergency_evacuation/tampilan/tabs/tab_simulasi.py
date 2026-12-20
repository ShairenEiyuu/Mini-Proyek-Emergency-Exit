"""Tab Simulasi: antrean evakuasi diproses satu per satu."""
from tkinter import ttk, messagebox

from struktur import EvacuationQueue, EvacuationLog


class TabSimulasiMixin:
    def buat_tab_simulasi(self):
        tab = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(tab, text="Simulasi")

        baris = ttk.Frame(tab)
        baris.pack(fill="x")

        self.btn_mulai = ttk.Button(
            baris, text="Mulai Simulasi", command=self.mulai_simulasi
        )
        self.btn_mulai.pack(side="left")

        self.btn_reset = ttk.Button(
            baris, text="Reset Penghuni", command=self.reset_simulasi
        )
        self.btn_reset.pack(side="left", padx=6)

        ttk.Label(
            tab,
            text="Simulasi ini bukan panduan evakuasi untuk gedung nyata.",
            foreground="#64748b"
        ).pack(anchor="w", pady=(6, 0))

        frame, self.teks_sim = self.buat_teks(tab, 22)
        frame.pack(fill="both", expand=True, pady=(6, 0))

    def mulai_simulasi(self):
        if self.sedang_simulasi:
            return

        antrean = EvacuationQueue()

        for orang in self.manager.list_occupants():
            if orang["status"] != "Sudah Dievakuasi":
                antrean.enqueue(orang)

        if antrean.is_empty():
            self.peringatan("Tidak ada penghuni yang perlu dievakuasi.")
            return

        self.antrean = antrean
        self.sedang_simulasi = True
        self.btn_mulai.state(["disabled"])
        self.btn_reset.state(["disabled"])
        self.rute_sorot = []

        self.set_teks(self.teks_sim, "=== ANTREAN EVAKUASI ===")
        nomor = 1
        saat_ini = antrean.front

        while saat_ini is not None:
            p = saat_ini.occupant
            self.tambah_teks(
                self.teks_sim,
                f"{nomor}. {p['id']} - {p['nama']} "
                f"(di {p['ruangan_sekarang']})"
            )
            saat_ini = saat_ini.next
            nomor += 1

        self.tambah_teks(self.teks_sim, "\n--- PROSES ---")
        self.set_status("Simulasi berjalan...")
        self.after(800, self.proses_berikutnya)

    def proses_berikutnya(self):
        if self.antrean.is_empty():
            self.selesai_simulasi()
            return

        orang = self.antrean.dequeue()
        self.manager.set_occupant_status(orang["id"], "Sedang Diproses")
        self.isi_tabel_penghuni()

        asal = orang["ruangan_sekarang"]
        node = self.graph.nodes.get(asal)

        # Sudah berada di pintu keluar
        if node is not None and node.node_type == "Pintu Keluar":
            self.manager.set_occupant_status(
                orang["id"], "Sudah Dievakuasi"
            )
            catatan = f"Sudah berada di pintu keluar {asal}"
            self.log.append(orang["id"], orang["nama"], "Berhasil", catatan)
            self.tambah_teks(
                self.teks_sim, f"[BERHASIL] {orang['nama']}: {catatan}"
            )
            self.refresh_semua()
            self.after(600, self.proses_berikutnya)
            return

        rute = self.graph.find_nearest_exit(asal)

        if rute is None:
            self.manager.set_occupant_status(
                orang["id"], "Belum Dievakuasi"
            )
            catatan = f"Tidak ada jalur keluar dari {asal}"
            self.log.append(orang["id"], orang["nama"], "Gagal", catatan)
            self.tambah_teks(
                self.teks_sim, f"[GAGAL]   {orang['nama']}: {catatan}"
            )
            self.rute_sorot = []
            self.refresh_semua()
            self.after(600, self.proses_berikutnya)
            return

        # Tampilkan rute dulu di denah, baru selesaikan
        self.rute_sorot = rute
        self.gambar_denah()
        self.set_status(f"Mengevakuasi {orang['nama']}...")
        self.after(1200, lambda: self.selesaikan_orang(orang, rute))

    def selesaikan_orang(self, orang, rute):
        self.manager.update_occupant_location(orang["id"], rute[-1])
        self.manager.set_occupant_status(orang["id"], "Sudah Dievakuasi")

        catatan = "Rute: " + " -> ".join(rute)
        self.log.append(orang["id"], orang["nama"], "Berhasil", catatan)
        self.tambah_teks(
            self.teks_sim, f"[BERHASIL] {orang['nama']}: {catatan}"
        )

        self.refresh_semua()
        self.after(600, self.proses_berikutnya)

    def selesai_simulasi(self):
        self.sedang_simulasi = False
        self.antrean = None
        self.rute_sorot = []
        self.btn_mulai.state(["!disabled"])
        self.btn_reset.state(["!disabled"])
        self.tambah_teks(self.teks_sim, "\nSimulasi selesai. Lihat tab Rekap.")
        self.set_status("Simulasi selesai.")
        self.refresh_semua()

    def reset_simulasi(self):
        if self.sedang_simulasi:
            return

        if not messagebox.askyesno(
            "Reset",
            "Kembalikan semua penghuni ke ruangan awal "
            "dan hapus riwayat evakuasi?",
            parent=self
        ):
            return

        for orang in self.manager.list_occupants():
            orang["ruangan_sekarang"] = orang["ruangan_awal"]
            orang["status"] = "Belum Dievakuasi"

        self.log = EvacuationLog()
        self.rute_sorot = []
        self.set_teks(self.teks_sim, "")
        self.set_status("Penghuni dikembalikan ke ruangan awal.")
        self.refresh_semua()
