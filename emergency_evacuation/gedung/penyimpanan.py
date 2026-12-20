"""Menyimpan & memuat data gedung ke file JSON, supaya perubahan
(tambah/hapus ruangan, jalur, penghuni, dst.) tidak hilang saat
program dibuka lagi. Dipakai oleh versi terminal maupun GUI."""
import json
import os

from .peta_default import LANTAI

# File disimpan di folder yang sama dengan main.py
DATA_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data_evakuasi.json"
)


def _posisi_lama(path):
    """Posisi denah dari file yang sudah ada (dipakai versi terminal
    supaya posisi buatan GUI tidak hilang saat menyimpan)."""
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f).get("posisi", {})
    except (OSError, ValueError, AttributeError):
        return {}


def save_data(manager, graph, log, posisi=None, path=DATA_FILE):
    """Menyimpan semua data ke file. Mengembalikan (ok, pesan)."""
    if posisi is None:
        posisi = _posisi_lama(path)

    riwayat = []
    saat_ini = log.head
    while saat_ini is not None:
        riwayat.append(dict(saat_ini.entry))
        saat_ini = saat_ini.next

    data = {
        "ruangan": [dict(r) for r in manager.list_rooms()],
        "koneksi": {
            node_id: list(node.neighbors)
            for node_id, node in graph.nodes.items()
        },
        "jalur_tutup": [sorted(p) for p in graph.closed_connections],
        "penghuni": [dict(o) for o in manager.list_occupants()],
        "riwayat": riwayat,
        "posisi": {
            node_id: list(posisi[node_id])
            for node_id in graph.nodes
            if node_id in posisi
        },
    }

    try:
        sementara = path + ".tmp"
        with open(sementara, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(sementara, path)
    except OSError as e:
        return False, f"Gagal menyimpan data: {e}"

    return True, "Perubahan berhasil disimpan."


def load_data(manager, graph, log, path=DATA_FILE):
    """Memuat data dari file ke manager, graph, dan log (harus masih
    kosong). Mengembalikan (berhasil, posisi). Kalau file belum ada
    atau rusak, tidak ada yang diubah dan berhasil = False."""
    if not os.path.exists(path):
        return False, {}

    # Baca & validasi dulu SEBELUM mengubah apa pun
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)

        ruangan = [
            (str(r["id"]), str(r["nama"]), str(r["jenis"]),
             bool(r["aktif"]),
             # file lama belum punya "lantai": pakai data bawaan
             str(r.get("lantai")
                 or LANTAI.get(str(r["id"]), "Belum ditentukan")))
            for r in data["ruangan"]
        ]
        id_ruangan = {r[0] for r in ruangan}

        koneksi = {
            str(k): [str(t) for t in v]
            for k, v in data["koneksi"].items()
        }
        tutup = [
            frozenset(str(x) for x in p) for p in data["jalur_tutup"]
        ]
        penghuni = [
            {
                "id": str(o["id"]),
                "nama": str(o["nama"]),
                "ruangan_awal": str(o["ruangan_awal"]),
                "ruangan_sekarang": str(o["ruangan_sekarang"]),
                "status": str(o["status"]),
            }
            for o in data["penghuni"]
        ]
        riwayat = [
            (str(e["occupant_id"]), str(e["name"]),
             str(e["result"]), str(e.get("note", "")))
            for e in data.get("riwayat", [])
        ]
        posisi = {
            str(k): (int(v[0]), int(v[1]))
            for k, v in data.get("posisi", {}).items()
        }
    except (OSError, ValueError, KeyError, TypeError, AttributeError,
            IndexError):
        return False, {}

    for room_id, nama, jenis, aktif, lantai in ruangan:
        manager.add_room(room_id, nama, jenis, lantai)
        manager.rooms_by_id[room_id]["aktif"] = aktif
        graph.add_node(room_id, nama, jenis)

    # Urutan tetangga dipertahankan agar hasil DFS tetap sama
    for node_id, daftar in koneksi.items():
        if node_id not in graph.nodes:
            continue
        for tetangga in daftar:
            if tetangga in graph.nodes:
                graph.nodes[node_id].add_neighbor(tetangga)

    for sambungan in tutup:
        if all(x in graph.nodes for x in sambungan):
            graph.closed_connections.add(sambungan)

    for orang in penghuni:
        if (orang["ruangan_awal"] in id_ruangan
                and orang["ruangan_sekarang"] in id_ruangan
                and orang["id"] not in manager.occupants_by_id):
            manager.occupants.append(orang)
            manager.occupants_by_id[orang["id"]] = orang

    for occupant_id, nama, hasil, catatan in riwayat:
        log.append(occupant_id, nama, hasil, catatan)

    return True, posisi
