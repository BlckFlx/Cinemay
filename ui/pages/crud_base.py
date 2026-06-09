import threading
import customtkinter as ctk
from typing import List, Optional
from ui.components.table_widget import DataTable

# Mockup renk paleti
PAGE_BG   = "#051424"   # background
HDR_TXT   = "#ffb3b6"   # primary
SUB_TXT   = "#e5bdbe"   # on-surface-variant
ACCENT    = "#e11d48"   # primary-container
BTN_EDIT  = "#1c2b3c"   # surface-container-high
BTN_DEL   = "#1a1a2e"   # dark
BTN_REF   = "#0d1c2d"   # surface-container-low
TXT       = "#d4e4fa"   # on-surface
SRCH_BG   = "#0d1c2d"
SRCH_BRDR = "#273647"


class CRUDPage(ctk.CTkFrame):
    """
    Tüm CRUD sayfaları için temel sınıf.
    İşlevler korundu + threading cache optimizasyonu.
    """
    page_title: str = "Sayfa"
    columns: List[str] = []

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color=PAGE_BG, **kwargs)
        self._selected_row: Optional[dict] = None
        self._cached_rows: List[dict] = []
        self._is_loading: bool = False
        self._build_base()

    def _build_base(self):
        # ── Üst başlık ────────────────────────────────────────────────────────
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=28, pady=(24, 10))

        # Başlık + açıklama
        title_block = ctk.CTkFrame(hdr, fg_color="transparent")
        title_block.pack(side="left")
        ctk.CTkLabel(
            title_block, text=self.page_title,
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color=HDR_TXT, anchor="w",
        ).pack(anchor="w")
        ctk.CTkLabel(
            title_block,
            text="Kayıtları yönetin, ekleyin, düzenleyin ve silin.",
            font=ctk.CTkFont(size=12),
            text_color=SUB_TXT, anchor="w",
        ).pack(anchor="w")

        # Aksiyon butonları
        btn_frame = ctk.CTkFrame(hdr, fg_color="transparent")
        btn_frame.pack(side="right")

        self._make_btn(btn_frame, "＋  Yeni",   ACCENT,   "#c41038", self._on_add)
        self._make_btn(btn_frame, "✎  Düzenle", BTN_EDIT, "#253545", self._on_edit)
        self._make_btn(btn_frame, "🗑  Sil",    BTN_DEL,  "#252535", self._on_delete)
        self._make_btn(btn_frame, "↻  Yenile",  BTN_REF,  "#152235", self.refresh)

        # ── Arama çubuğu ──────────────────────────────────────────────────────
        srch = ctk.CTkFrame(self, fg_color="transparent")
        srch.pack(fill="x", padx=28, pady=(0, 10))
        self._search_var = ctk.StringVar()
        self._search_var.trace_add("write", lambda *_: self._on_search())
        ctk.CTkEntry(
            srch, textvariable=self._search_var,
            placeholder_text="🔍   Ara...",
            height=38, corner_radius=20,
            fg_color=SRCH_BG, text_color=TXT,
            placeholder_text_color="#5a7a93",
            border_color=SRCH_BRDR, border_width=1,
        ).pack(fill="x")

        # ── Tablo ─────────────────────────────────────────────────────────────
        self._table = DataTable(
            self, columns=self.columns,
            on_select=self._on_row_select,
        )
        self._table.pack(fill="both", expand=True, padx=28, pady=(0, 12))

        # ── Status bar ────────────────────────────────────────────────────────
        self._status = ctk.CTkLabel(
            self, text="",
            font=ctk.CTkFont(size=11),
            text_color=SUB_TXT, anchor="w",
        )
        self._status.pack(anchor="w", padx=28, pady=(0, 8))

    @staticmethod
    def _make_btn(parent, text, fg, hover, cmd):
        ctk.CTkButton(
            parent, text=text,
            width=100, height=36, corner_radius=8,
            fg_color=fg, hover_color=hover,
            text_color=TXT, font=ctk.CTkFont(size=12),
            command=cmd,
        ).pack(side="left", padx=3)

    # ── Override edilecekler ──────────────────────────────────────────────────
    def _to_row_dict(self, obj) -> dict:
        raise NotImplementedError

    def _get_all(self) -> list:
        raise NotImplementedError

    def _build_add_form(self):
        raise NotImplementedError

    def _build_edit_form(self, row: dict):
        raise NotImplementedError

    def _delete_record(self, row: dict) -> bool:
        raise NotImplementedError

    # ── Threading + cache ─────────────────────────────────────────────────────
    def refresh(self):
        if self._is_loading:
            return
        self._is_loading = True
        self._status.configure(text="⏳  Yükleniyor...", text_color=SUB_TXT)
        threading.Thread(target=self._fetch_worker, daemon=True).start()

    def _fetch_worker(self):
        try:
            objects = self._get_all()
            rows = [self._to_row_dict(o) for o in objects]
            self.after(0, lambda: self._render_rows(rows))
        except Exception as e:
            self.after(0, lambda err=e: self._on_fetch_error(err))

    def _render_rows(self, rows: List[dict]):
        self._cached_rows = rows
        self._is_loading = False
        query = self._search_var.get().lower()
        if query:
            self._apply_filter(query)
        else:
            self._table.load(rows)
            self._status.configure(
                text=f"{len(rows)} kayıt listelendi.",
                text_color=SUB_TXT)

    def _on_fetch_error(self, err):
        self._is_loading = False
        self._status.configure(text=f"Hata: {err}", text_color="#ffb4ab")

    def _on_row_select(self, row: dict):
        self._selected_row = row

    def _on_add(self):
        self._build_add_form()

    def _on_edit(self):
        if not self._selected_row:
            self._status.configure(
                text="⚠  Lütfen bir kayıt seçin.", text_color="#ffb95f")
            return
        self._build_edit_form(self._selected_row)

    def _on_delete(self):
        if not self._selected_row:
            self._status.configure(
                text="⚠  Lütfen bir kayıt seçin.", text_color="#ffb95f")
            return
        # Onay dialogu
        dlg = ctk.CTkToplevel(self)
        dlg.title("Silme Onayı")
        dlg.grab_set()
        dlg.resizable(False, False)
        dlg.configure(fg_color="#051424")
        ctk.CTkLabel(
            dlg, text="Bu kaydı silmek istediğinize emin misiniz?",
            text_color="#d4e4fa", padx=24, pady=12,
            font=ctk.CTkFont(size=13),
        ).pack()
        bf = ctk.CTkFrame(dlg, fg_color="transparent")
        bf.pack(pady=12)
        ctk.CTkButton(
            bf, text="Evet, Sil",
            fg_color="#e11d48", hover_color="#c41038",
            text_color="#fffaf9", corner_radius=8, width=100,
            command=lambda: self._confirm_delete(dlg),
        ).pack(side="left", padx=8)
        ctk.CTkButton(
            bf, text="İptal",
            fg_color="#1c2b3c", hover_color="#273647",
            text_color="#d4e4fa", corner_radius=8, width=80,
            command=dlg.destroy,
        ).pack(side="left", padx=8)

    def _confirm_delete(self, dlg):
        dlg.destroy()
        try:
            ok = self._delete_record(self._selected_row)
            if ok:
                self._status.configure(
                    text="✓  Kayıt silindi.", text_color="#74d8bd")
                self._selected_row = None
                self.refresh()
            else:
                self._status.configure(
                    text="Silme başarısız.", text_color="#ffb4ab")
        except Exception as e:
            self._status.configure(text=f"Hata: {e}", text_color="#ffb4ab")

    def _on_search(self):
        query = self._search_var.get().lower()
        if not self._cached_rows and not self._is_loading:
            self.refresh()
            return
        self._apply_filter(query)

    def _apply_filter(self, query: str):
        if not query:
            self._table.load(self._cached_rows)
            self._status.configure(
                text=f"{len(self._cached_rows)} kayıt listelendi.",
                text_color=SUB_TXT)
            return
        filtered = [
            r for r in self._cached_rows
            if any(query in str(v).lower() for v in r.values())
        ]
        self._table.load(filtered)
        self._status.configure(
            text=f"{len(filtered)} sonuç bulundu.", text_color=SUB_TXT)