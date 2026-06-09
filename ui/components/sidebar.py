import customtkinter as ctk
from typing import Callable, Dict


NAV_ITEMS = [
    ("🏠", "Dashboard",    "dashboard"),
    ("🎬", "Film Kataloğu","movies"),
    ("🎭", "Salonlar",     "halls"),
    ("💺", "Koltuklar",    "seats"),
    ("📅", "Seanslar",     "showtimes"),
    ("👥", "Müşteriler",   "customers"),
    ("🎟", "Biletler",     "tickets"),
]

BG           = "#122131"
ACTIVE_BG    = "#1c2b3c"
ACTIVE_TXT   = "#ffb3b6"
INACTIVE_TXT = "#e5bdbe"
BRAND_RED    = "#e11d48"


class Sidebar(ctk.CTkFrame):
    """Cinemay navigasyon kenar çubuğu — dark cinema teması."""

    def __init__(self, master, on_navigate: Callable[[str], None], **kwargs):
        super().__init__(master, width=240, corner_radius=0, **kwargs)
        self.on_navigate = on_navigate
        self._buttons: Dict[str, ctk.CTkButton] = {}
        self._active_page: str = ""
        self._build()

    def _build(self):
        self.grid_propagate(False)
        self.configure(fg_color=BG)

        # ── Logo ──────────────────────────────────────────────────────────────
        logo_outer = ctk.CTkFrame(self, fg_color="transparent")
        logo_outer.pack(fill="x", padx=20, pady=(28, 6))

        icon_box = ctk.CTkFrame(logo_outer, width=44, height=44,
                                corner_radius=10, fg_color=BRAND_RED)
        icon_box.pack(side="left")
        icon_box.pack_propagate(False)
        ctk.CTkLabel(icon_box, text="🎬", font=ctk.CTkFont(size=20)
                     ).place(relx=0.5, rely=0.5, anchor="center")

        brand = ctk.CTkFrame(logo_outer, fg_color="transparent")
        brand.pack(side="left", padx=10)
        ctk.CTkLabel(brand, text="Cinemay",
                     font=ctk.CTkFont(size=18, weight="bold"),
                     text_color=ACTIVE_TXT, anchor="w").pack(anchor="w")
        ctk.CTkLabel(brand, text="Box Office Management",
                     font=ctk.CTkFont(size=10),
                     text_color="#5a7a93", anchor="w").pack(anchor="w")

        # Ayraç
        ctk.CTkFrame(self, height=1, fg_color="#1c2b3c").pack(
            fill="x", padx=16, pady=(12, 8))

        # ── Nav butonları ─────────────────────────────────────────────────────
        nav = ctk.CTkFrame(self, fg_color="transparent")
        nav.pack(fill="both", expand=True, padx=10)

        for icon, label, key in NAV_ITEMS:
            btn = ctk.CTkButton(
                nav,
                text=f"  {icon}  {label}",
                anchor="w",
                height=44,
                corner_radius=10,
                border_width=0,
                fg_color="transparent",
                hover_color="#1c2b3c",
                text_color=INACTIVE_TXT,
                font=ctk.CTkFont(size=13),
                # Buton sadece on_navigate'i çağırır — set_active DEĞİL
                command=lambda k=key: self._btn_clicked(k),
            )
            btn.pack(fill="x", pady=2)
            self._buttons[key] = btn

        # Ayraç
        ctk.CTkFrame(self, height=1, fg_color="#1c2b3c").pack(
            fill="x", padx=16, pady=(8, 0))

        # ── Quick Book CTA ────────────────────────────────────────────────────
        cta = ctk.CTkFrame(self, fg_color="transparent")
        cta.pack(fill="x", padx=16, pady=16)
        ctk.CTkButton(
            cta, text="＋  Quick Book", height=44, corner_radius=10,
            fg_color=BRAND_RED, hover_color="#c41038",
            text_color="#fffaf9",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._quick_book,
        ).pack(fill="x")

        ctk.CTkLabel(self, text="Onur Kuday\n24640140020",
                     font=ctk.CTkFont(size=10),
                     text_color="#2a3f52",
                     justify="center").pack(side="bottom", pady=8)

    def _btn_clicked(self, page_key: str):
        """Kullanıcı tıkladığında: görsel güncelle + callback tetikle."""
        self._update_visual(page_key)
        self.on_navigate(page_key)

    def _update_visual(self, page_key: str):
        """Sadece buton renklerini günceller — callback ÇAĞIRMAZ."""
        if self._active_page and self._active_page in self._buttons:
            self._buttons[self._active_page].configure(
                fg_color="transparent", text_color=INACTIVE_TXT)
        if page_key in self._buttons:
            self._buttons[page_key].configure(
                fg_color=ACTIVE_BG, text_color=ACTIVE_TXT)
        self._active_page = page_key

    def _quick_book(self):
        """Quick Book CTA — Biletler sayfasına gidip direkt satın alma dialogunu açar."""
        self._btn_clicked("tickets")
        # App penceresi üzerinden TicketsPage'e ulaşıp _on_add tetikle
        try:
            app = self.winfo_toplevel()
            tickets_page = app._pages.get("tickets")
            if tickets_page:
                self.after(100, tickets_page._on_add)
        except Exception:
            pass  # Sayfa henüz yüklenmediyse sessizce geç

    def set_active(self, page_key: str):
        """
        app.py tarafından çağrılır — sadece görsel günceller,
        on_navigate'i tekrar tetiklemez (sonsuz döngü olmaz).
        """
        self._update_visual(page_key)