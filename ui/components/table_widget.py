import customtkinter as ctk
from typing import List, Callable, Optional

# Renk paleti
HDR_BG   = "#0d1c2d"
HDR_TXT  = "#ffb3b6"
ROW_ODD  = "#122131"
ROW_EVEN = "#0f1c2b"
ROW_SEL  = "#1c3a52"     # seçili satır
ROW_TXT  = "#d4e4fa"
SEP_CLR  = "#2a4a6a"     # sütun ve satır arası çizgi rengi
SEL_BORDER = "#e11d48"   # seçili satır sol border aksanı


class DataTable(ctk.CTkFrame):
    """
    Yeniden kullanılabilir veri tablosu — Excel benzeri çizgi grid.
    Sütunlar dikey çizgiyle, satırlar yatay çizgiyle ayrılır.
    Seçili satır kırmızı sol-border ile işaretlenir.
    """

    def __init__(self, master, columns: List[str],
                 on_select: Optional[Callable] = None, **kwargs):
        super().__init__(master, **kwargs)
        self.columns = columns
        self.on_select = on_select
        self._rows: List[dict] = []
        self._selected_index: Optional[int] = None
        self._row_frames: List[ctk.CTkFrame] = []
        self._build()

    def _build(self):
        self.configure(fg_color="transparent")
        self.pack_propagate(True)

        # ── Header ────────────────────────────────────────────────────────────
        hdr_outer = ctk.CTkFrame(self, fg_color=HDR_BG, corner_radius=8, height=38)
        hdr_outer.pack(fill="x", side="top")
        hdr_outer.pack_propagate(False)

        for i, col in enumerate(self.columns):
            if i > 0:
                ctk.CTkFrame(hdr_outer, width=1, fg_color=SEP_CLR,
                             corner_radius=0).pack(side="left", fill="y", pady=4)
            ctk.CTkLabel(
                hdr_outer, text=col.upper(),
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color=HDR_TXT, anchor="w",
            ).pack(side="left", padx=(14, 6), expand=True, fill="x")

        # ── Scrollable body ───────────────────────────────────────────────────
        self._scroll = ctk.CTkScrollableFrame(
            self, fg_color="#0a1828", corner_radius=8,
            scrollbar_button_color="#273647",
            scrollbar_button_hover_color="#5c3f40",
        )
        self._scroll.pack(fill="both", expand=True, pady=(1, 0))

    def load(self, rows: List[dict]):
        self._rows = rows
        self._selected_index = None
        self._row_frames = []

        for w in self._scroll.winfo_children():
            w.destroy()

        self._scroll.update_idletasks()

        for r_idx, row in enumerate(rows):
            bg = ROW_ODD if r_idx % 2 == 0 else ROW_EVEN
            self._render_row(r_idx, row, bg)

            # Satır altı yatay çizgi (son satır hariç)
            if r_idx < len(rows) - 1:
                ctk.CTkFrame(
                    self._scroll, height=1,
                    fg_color=SEP_CLR, corner_radius=0,
                ).pack(fill="x")

    def _render_row(self, r_idx: int, row: dict, bg: str):
        """Tek bir satırı grid'e render eder."""
        # Tüm sütunları kapsayan tek bir container frame — pack ile yükseklik sabit kalır
        rf = ctk.CTkFrame(self._scroll, fg_color=bg, corner_radius=0, height=32)
        rf.pack(fill="x", pady=0)
        rf.pack_propagate(False)  # frame yüksekliğini sabit tutar
        self._row_frames.append(rf)

        # Sol aksanlı ince çubuk
        accent_bar = ctk.CTkFrame(rf, width=3, fg_color="transparent", corner_radius=0)
        accent_bar.pack(side="left", fill="y")
        rf._accent_bar = accent_bar

        for c_idx, col in enumerate(self.columns):
            # Dikey ayraç (ilk sütun hariç)
            if c_idx > 0:
                ctk.CTkFrame(rf, width=1, fg_color=SEP_CLR,
                             corner_radius=0).pack(side="left", fill="y")

            val = str(row.get(col, ""))
            lbl = ctk.CTkLabel(
                rf, text=val,
                font=ctk.CTkFont(size=12),
                anchor="w", text_color=ROW_TXT,
                width=max(80, 160 // len(self.columns) * 2),
                height=28,
            )
            lbl.pack(side="left", padx=(10, 4), expand=True, fill="x")
            lbl.bind("<Button-1>", lambda e, i=r_idx: self._select(i))

        rf.bind("<Button-1>", lambda e, i=r_idx: self._select(i))

    def _select(self, index: int):
        # Önceki seçimi sıfırla
        if self._selected_index is not None and \
                self._selected_index < len(self._row_frames):
            prev = self._row_frames[self._selected_index]
            orig = ROW_ODD if self._selected_index % 2 == 0 else ROW_EVEN
            prev.configure(fg_color=orig)
            prev._accent_bar.configure(fg_color="transparent")

        self._selected_index = index
        if index < len(self._row_frames):
            rf = self._row_frames[index]
            rf.configure(fg_color=ROW_SEL)
            rf._accent_bar.configure(fg_color=SEL_BORDER)

        if self.on_select and index < len(self._rows):
            self.on_select(self._rows[index])

    def get_selected(self) -> Optional[dict]:
        if self._selected_index is not None and \
                self._selected_index < len(self._rows):
            return self._rows[self._selected_index]
        return None

    def clear(self):
        self.load([])