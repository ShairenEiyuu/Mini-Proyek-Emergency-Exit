"""Tab Struktur: tampilan Tree gedung."""
from tkinter import ttk

from main import bangun_tree


class TabStrukturMixin:
    def buat_tab_struktur(self):
        tab = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(tab, text="Struktur")

        ttk.Label(
            tab, text="Struktur gedung (Tree): Gedung > Lantai > Lokasi"
        ).pack(anchor="w", pady=(0, 6))

        self.tree_struktur = ttk.Treeview(tab, show="tree")
        self.tree_struktur.pack(fill="both", expand=True)

    def refresh_struktur(self):
        self.tree_struktur.delete(*self.tree_struktur.get_children())

        def tambah(induk, node):
            iid = self.tree_struktur.insert(
                induk, "end", text=node.name, open=True
            )
            for anak in node.children:
                tambah(iid, anak)

        tambah("", bangun_tree(self.manager).root)
