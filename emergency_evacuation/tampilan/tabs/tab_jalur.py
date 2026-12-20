"""Tab Cari Jalur: rute terpendek (BFS) dan alternatif (DFS)."""
from tkinter import ttk

from gedung.peta_default import get_titik_kumpul


class TabJalurMixin:
    def buat_tab_jalur(self):
        tab = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(tab, text="Cari Jalur")

        baris = ttk.Frame(tab)
        baris.pack(fill="x")

        ttk.Label(baris, text="Lokasi awal").pack(side="left")
        self.cb_start = self.buat_combo(baris, 12)
        self.cb_start.pack(side="left", padx=6)
        ttk.Button(
            baris, text="Cari Jalur", command=self.cari_jalur
        ).pack(side="left")
        ttk.Button(
            baris, text="Hapus sorotan", command=self.hapus_sorotan
        ).pack(side="left", padx=6)

        frame, self.teks_jalur = self.buat_teks(tab, 20)
        frame.pack(fill="both", expand=True, pady=(8, 0))
        self.set_teks(
            self.teks_jalur,
            "Pilih lokasi awal lalu klik Cari Jalur.\n"
            "Rute terpendek akan disorot hijau di denah."
        )

    def cari_jalur(self):
        if self.terkunci():
            return

        start = self.cb_start.get().strip().upper()

        if start not in self.graph.nodes:
            self.peringatan("Pilih lokasi awal yang valid.")
            return

        if self.graph.nodes[start].node_type == "Pintu Keluar":
            self.set_teks(
                self.teks_jalur,
                "Lokasi ini sudah merupakan pintu keluar."
            )
            self.rute_sorot = []
            self.gambar_denah()
            return

        rute = self.graph.find_nearest_exit(start)

        if rute is None:
            self.rute_sorot = []
            self.gambar_denah()
            self.set_teks(
                self.teks_jalur,
                "Tidak ada jalur yang tersedia menuju pintu keluar!"
            )
            self.set_status("Tidak ada jalur keluar dari " + start)
            return

        nama = [self.graph.nodes[n].name for n in rute]
        baris = [
            "[Rute evakuasi terpendek - BFS]",
            "Rute   : " + " -> ".join(rute),
            "Nama   : " + " -> ".join(nama),
            f"Langkah: {len(rute) - 1}",
            "Titik kumpul: " + get_titik_kumpul(rute[-1]),
            "",
            "[Jalur alternatif - Stack/DFS]",
        ]

        alternatif = [
            r for r in self.graph.find_all_routes(start) if r != rute
        ]

        if not alternatif:
            baris.append("Tidak ada jalur alternatif.")
        else:
            for no, jalur in enumerate(alternatif[:5], start=1):
                baris.append(
                    f"{no}. {' -> '.join(jalur)} "
                    f"({len(jalur) - 1} langkah)"
                )
            if len(alternatif) > 5:
                baris.append(
                    f"... dan {len(alternatif) - 5} jalur lainnya."
                )

        self.set_teks(self.teks_jalur, "\n".join(baris))
        self.rute_sorot = rute
        self.gambar_denah()
        self.set_status(f"Rute terpendek dari {start}: {len(rute) - 1} langkah.")

    def hapus_sorotan(self):
        if self.terkunci():
            return

        self.rute_sorot = []
        self.gambar_denah()
