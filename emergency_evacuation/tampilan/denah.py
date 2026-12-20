"""Menggambar denah gedung di Canvas."""
from .theme import WARNA_JENIS, POSISI_DEFAULT, SLOT_LANTAI


class DenahMixin:
    def posisi_node(self, node_id):
        if node_id not in self.posisi:
            if node_id in POSISI_DEFAULT:
                self.posisi[node_id] = POSISI_DEFAULT[node_id]
            else:
                terpakai = set(self.posisi.values())
                lantai = self.manager.rooms_by_id.get(
                    node_id, {}
                ).get("lantai")
                slot = None

                # Slot kosong di lantai yang dipilih
                for calon in SLOT_LANTAI.get(lantai, []):
                    if calon not in terpakai:
                        slot = calon
                        break

                # Lantai penuh / belum ditentukan: baris bawah denah
                urutan = 0
                while slot is None:
                    calon = (
                        75 + 95 * (urutan % 7),
                        460 + 40 * (urutan // 7),
                    )
                    if calon not in terpakai:
                        slot = calon
                    urutan += 1

                self.posisi[node_id] = slot

        return self.posisi[node_id]

    def gambar_denah(self):
        c = self.canvas
        c.delete("all")

        # Latar lantai
        c.create_rectangle(
            15, 15, 685, 205, fill="#f8fafc", outline="#cbd5e1"
        )
        c.create_text(
            25, 25, text="Lantai 2", anchor="w",
            font=("Arial", 9, "bold"), fill="#64748b"
        )
        c.create_rectangle(
            15, 215, 685, 435, fill="#f8fafc", outline="#cbd5e1"
        )
        c.create_text(
            25, 225, text="Lantai 1", anchor="w",
            font=("Arial", 9, "bold"), fill="#64748b"
        )

        pasangan_rute = {
            frozenset(p)
            for p in zip(self.rute_sorot, self.rute_sorot[1:])
        }

        # Jalur
        for node_id, node in self.graph.nodes.items():
            x1, y1 = self.posisi_node(node_id)

            for tetangga in node.neighbors:
                if node_id >= tetangga:
                    continue

                x2, y2 = self.posisi_node(tetangga)
                sambungan = frozenset([node_id, tetangga])

                if sambungan in pasangan_rute:
                    c.create_line(
                        x1, y1, x2, y2, fill="#16a34a", width=5
                    )
                elif sambungan in self.graph.closed_connections:
                    c.create_line(
                        x1, y1, x2, y2, fill="#dc2626",
                        width=3, dash=(6, 4)
                    )
                else:
                    c.create_line(
                        x1, y1, x2, y2, fill="#6b7280", width=2
                    )

        # Penghuni per lokasi
        penghuni_di = {}
        for p in self.manager.list_occupants():
            penghuni_di.setdefault(p["ruangan_sekarang"], []).append(p)

        # Lokasi
        for node_id, node in self.graph.nodes.items():
            x, y = self.posisi_node(node_id)
            data = self.manager.rooms_by_id.get(node_id, {})
            aktif = data.get("aktif", True)
            di_rute = node_id in self.rute_sorot

            if di_rute:
                outline, lebar = "#16a34a", 3
            elif not aktif:
                outline, lebar = "#dc2626", 3
            else:
                outline, lebar = "#475569", 1

            fill = "#fecaca" if not aktif else WARNA_JENIS.get(
                node.node_type, "#ffffff"
            )

            c.create_rectangle(
                x - 40, y - 15, x + 40, y + 15,
                fill=fill, outline=outline, width=lebar
            )
            c.create_text(
                x, y, text=node_id, font=("Arial", 9, "bold")
            )
            c.create_text(
                x, y + 25, text=node.name,
                font=("Arial", 8), fill="#334155"
            )

            daftar = penghuni_di.get(node_id, [])
            for i, p in enumerate(daftar[:3]):
                selesai = p["status"] == "Sudah Dievakuasi"
                c.create_text(
                    x, y + 38 + 12 * i,
                    text=f"\u25cf {p['nama']}",
                    fill="#15803d" if selesai else "#1d4ed8",
                    font=("Arial", 8)
                )

            if len(daftar) > 3:
                c.create_text(
                    x, y + 38 + 36, text=f"+{len(daftar) - 3} lagi",
                    fill="#64748b", font=("Arial", 8)
                )

        self.gambar_legenda()

    def gambar_legenda(self):
        c = self.canvas
        y = 508

        item = [
            (WARNA_JENIS["Ruangan"], "Ruangan"),
            (WARNA_JENIS["Koridor"], "Koridor"),
            (WARNA_JENIS["Tangga"], "Tangga"),
            (WARNA_JENIS["Pintu Keluar"], "Pintu Keluar"),
            ("#fecaca", "Tertutup"),
        ]

        x = 20
        for warna, teks in item:
            c.create_rectangle(
                x, y - 6, x + 12, y + 6, fill=warna, outline="#475569"
            )
            c.create_text(
                x + 17, y, text=teks, anchor="w", font=("Arial", 8)
            )
            x += 88 if teks != "Pintu Keluar" else 100

        c.create_line(x + 10, y, x + 30, y, fill="#16a34a", width=5)
        c.create_text(
            x + 35, y, text="Rute", anchor="w", font=("Arial", 8)
        )
        x += 85
        c.create_line(
            x, y, x + 20, y, fill="#dc2626", width=3, dash=(6, 4)
        )
        c.create_text(
            x + 25, y, text="Ditutup", anchor="w", font=("Arial", 8)
        )
