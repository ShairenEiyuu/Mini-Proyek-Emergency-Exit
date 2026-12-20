"""Fungsi bantu untuk membuat widget & menampilkan pesan."""
import tkinter as tk
from tkinter import ttk, messagebox


class HelperWidgetMixin:
    # --- helper widget -------------------------------------------
    def buat_tabel(self, parent, kolom, lebar, tinggi=7):
        frame = ttk.Frame(parent)
        tree = ttk.Treeview(
            frame, columns=[k for k, _ in kolom],
            show="headings", height=tinggi, selectmode="browse"
        )
        for (kunci, judul), w in zip(kolom, lebar):
            tree.heading(kunci, text=judul)
            tree.column(kunci, width=w, anchor="w")

        sb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        return frame, tree

    def buat_teks(self, parent, tinggi):
        frame = ttk.Frame(parent)
        teks = tk.Text(
            frame, height=tinggi, wrap="word",
            state="disabled", font="TkFixedFont"
        )
        sb = ttk.Scrollbar(frame, orient="vertical", command=teks.yview)
        teks.configure(yscrollcommand=sb.set)
        teks.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        return frame, teks

    def buat_combo(self, parent, lebar=14):
        combo = ttk.Combobox(parent, width=lebar, state="readonly")
        self.daftar_combo.append(combo)
        return combo

    def set_teks(self, widget, isi):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", isi)
        widget.configure(state="disabled")

    def tambah_teks(self, widget, baris):
        widget.configure(state="normal")
        widget.insert("end", baris + "\n")
        widget.see("end")
        widget.configure(state="disabled")

    def set_status(self, pesan):
        self.status_var.set(pesan)

    def peringatan(self, pesan):
        self.set_status(pesan)
        messagebox.showwarning("Peringatan", pesan, parent=self)

    def terkunci(self):
        if self.sedang_simulasi:
            self.set_status("Tunggu simulasi selesai dulu.")
            return True
        return False

    def terpilih(self, tree):
        pilihan = tree.selection()
        return pilihan[0] if pilihan else None
