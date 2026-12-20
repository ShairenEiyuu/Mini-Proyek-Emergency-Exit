# Tema tampilan GUI: jenis lokasi, warna, dan posisi denah.

JENIS = ["Ruangan", "Koridor", "Tangga", "Pintu Keluar"]

WARNA_JENIS = {
    "Ruangan": "#bfdbfe",
    "Koridor": "#e5e7eb",
    "Tangga": "#fde68a",
    "Pintu Keluar": "#bbf7d0",
}

# Posisi tiap lokasi di kanvas untuk denah bawaan (peta_default.py).
# Lokasi baru yang ditambahkan lewat GUI diletakkan otomatis di baris bawah.
POSISI_DEFAULT = {
    "R201": (120, 75),
    "R202": (580, 75),
    "COR-B": (120, 150),
    "COR-C": (580, 150),
    "ST-1": (120, 270),
    "COR-A": (280, 270),
    "LOBI": (440, 270),
    "ST-2": (580, 270),
    "R101": (200, 375),
    "EXIT-A": (350, 375),
    "EXIT-B": (440, 375),
}


# Pilihan lantai saat menambah lokasi.
LANTAI_PILIHAN = ["Lantai 1", "Lantai 2"]

# Slot kosong di denah untuk lokasi baru, per lantai (tidak menimpa
# lokasi bawaan dan tidak dilewati garis jalur bawaan). Kalau semua
# slot terpakai, lokasi baru diletakkan di baris bawah denah.
SLOT_LANTAI = {
    "Lantai 2": [(250, 150), (350, 150), (450, 150)],
    "Lantai 1": [(100, 375), (530, 375), (620, 375)],
}
