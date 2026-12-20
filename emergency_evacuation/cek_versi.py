"""Cek apakah semua file proyek sudah versi terbaru dan ada di folder
yang benar. Jalankan dari folder proyek:  python cek_versi.py"""
import os

BASE = os.path.dirname(os.path.abspath(__file__))

# file -> teks yang HARUS ada di dalamnya (penanda versi terbaru)
HARUS = {
    "main.py": ["def hapus_lokasi", "PILIHAN_LANTAI", "save_data"],
    "main_gui.py": ["tampilan.app"],
    "gedung/__init__.py": [],
    "gedung/data_gedung.py": ["def delete_room", '"lantai"'],
    "gedung/peta_default.py": ["LANTAI.get(room_id"],
    "gedung/penyimpanan.py": ["def save_data", "def load_data"],
    "struktur/graph.py": ["def remove_node"],
    "tampilan/__init__.py": [],
    "tampilan/app.py": ["def simpan_data", "def tutup_aplikasi",
                        "from .tabs import"],
    "tampilan/theme.py": ["SLOT_LANTAI", "LANTAI_PILIHAN"],
    "tampilan/denah.py": ["SLOT_LANTAI"],
    "tampilan/helper_widget.py": [],
    "tampilan/tabs/__init__.py": [],
    "tampilan/tabs/tab_bangunan.py": ["cb_lantai", "hapus_lokasi_terpilih"],
    "tampilan/tabs/tab_penghuni.py": [],
    "tampilan/tabs/tab_jalur.py": [],
    "tampilan/tabs/tab_simulasi.py": [],
    "tampilan/tabs/tab_rekap.py": [],
    "tampilan/tabs/tab_struktur.py": [],
}

# file lama yang seharusnya sudah tidak ada
USANG = [
    "gui.py",
    "tampilan/konstanta.py",
    "tampilan/tab_bangunan.py",
    "tampilan/tab_penghuni.py",
    "tampilan/tab_jalur.py",
    "tampilan/tab_simulasi.py",
    "tampilan/tab_rekap.py",
    "tampilan/tab_struktur.py",
]

masalah = 0

print(f"Folder proyek: {BASE}\n")

for path, penanda in HARUS.items():
    lengkap = os.path.join(BASE, *path.split("/"))

    if not os.path.exists(lengkap):
        print(f"SALAH  {path}  -> file tidak ada / salah folder")
        masalah += 1
        continue

    with open(lengkap, encoding="utf-8") as f:
        isi = f.read()

    hilang = [p for p in penanda if p not in isi]

    if hilang:
        print(f"SALAH  {path}  -> masih versi lama (tidak ada: "
              f"{', '.join(hilang)})")
        masalah += 1
    else:
        print(f"OK     {path}")

for path in USANG:
    if os.path.exists(os.path.join(BASE, *path.split("/"))):
        print(f"HAPUS  {path}  -> file lama, sudah tidak dipakai")
        masalah += 1

print()
if masalah:
    print(f"{masalah} masalah. Ganti/hapus file di atas dengan versi "
          "terbaru, lalu jalankan skrip ini lagi.")
else:
    print("Semua file sudah versi terbaru dan di tempat yang benar.")
