"""Tab Rekap: ringkasan evakuasi dan riwayat (Linked List)."""
from tkinter import ttk

from gedung.peta_default import get_titik_kumpul


class TabRekapMixin:
    def buat_tab_rekap(self):
        tab = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(tab, text="Rekap")

        ttk.Button(
            tab, text="Refresh", command=self.refresh_rekap
        ).pack(anchor="w")

        frame, self.teks_rekap = self.buat_teks(tab, 24)
        frame.pack(fill="both", expand=True, pady=(6, 0))

    def refresh_rekap(self):
        daftar = self.manager.list_occupants()
        sudah = [p for p in daftar if p["status"] == "Sudah Dievakuasi"]
        belum = [p for p in daftar if p["status"] != "Sudah Dievakuasi"]

        baris = [
            "=== REKAP EVAKUASI ===",
            f"Total penghuni   : {len(daftar)}",
            f"Sudah dievakuasi : {len(sudah)}",
            f"Belum dievakuasi : {len(belum)}",
        ]

        if sudah:
            baris.append("\nSudah dievakuasi:")
            for p in sudah:
                titik = get_titik_kumpul(p["ruangan_sekarang"])
                baris.append(
                    f"  - {p['id']} {p['nama']} (titik kumpul: {titik})"
                )

        if belum:
            baris.append("\nBelum dievakuasi:")
            for p in belum:
                baris.append(
                    f"  - {p['id']} {p['nama']} (di {p['ruangan_sekarang']})"
                )

        baris.append("\n=== RIWAYAT EVAKUASI ===")

        if self.log.is_empty():
            baris.append("Belum ada riwayat evakuasi.")
        else:
            ringkas = self.log.summary()
            baris.append(
                f"{ringkas['total']} catatan "
                f"({ringkas['berhasil']} berhasil, {ringkas['gagal']} gagal)"
            )

            saat_ini = self.log.head
            nomor = 1

            while saat_ini is not None:
                data = saat_ini.entry
                baris.append(
                    f"{nomor}. {data['occupant_id']} - {data['name']}"
                )
                baris.append(f"   Hasil  : {data['result']}")
                baris.append(f"   Catatan: {data['note']}")
                saat_ini = saat_ini.next
                nomor += 1

        self.set_teks(self.teks_rekap, "\n".join(baris))
