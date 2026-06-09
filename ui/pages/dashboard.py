import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import customtkinter as ctk
from services.services import (
    CustomerService, MovieService, HallService,
    SeatService, ShowtimeService, TicketService,
)

# Renk paleti
BG        = "#051424"
CARD_BG   = "#0d1c2d"
PANEL_BG  = "#122131"
PRIMARY   = "#ffb3b6"
SECONDARY = "#ffb95f"
TERTIARY  = "#74d8bd"
ACCENT    = "#e11d48"
TXT       = "#d4e4fa"
TXT_MUTED = "#e5bdbe"
BORDER    = "#273647"

STAT_CARDS = [
    ("🎬", "Filmler",    "movies",    ACCENT),
    ("🎭", "Salonlar",   "halls",     "#0f3460"),
    ("📅", "Seanslar",   "showtimes", "#004d80"),
    ("🎟", "Biletler",   "tickets",   "#533483"),
    ("👥", "Müşteriler", "customers", "#005142"),
]


class DashboardPage(ctk.CTkFrame):
    """Dashboard — paralel fetch, dark cinema teması."""

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color=BG, **kwargs)
        self._services = {
            "customers": CustomerService(), "movies": MovieService(),
            "halls": HallService(), "seats": SeatService(),
            "showtimes": ShowtimeService(), "tickets": TicketService(),
        }
        self._is_loading = False
        self._build()

    def _build(self):
        # ── Sayfa başlığı ─────────────────────────────────────────────────────
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=28, pady=(24, 4))
        ctk.CTkLabel(
            hdr, text="Dashboard",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color=PRIMARY, anchor="w",
        ).pack(anchor="w")
        ctk.CTkLabel(
            hdr, text="Sinema yönetim sistemine hoş geldiniz",
            font=ctk.CTkFont(size=12), text_color=TXT_MUTED, anchor="w",
        ).pack(anchor="w")

        # ── İstatistik kartları ───────────────────────────────────────────────
        cards = ctk.CTkFrame(self, fg_color="transparent")
        cards.pack(fill="x", padx=28, pady=12)

        self._stat_labels: dict = {}
        for col, (icon, label, key, color) in enumerate(STAT_CARDS):
            cards.grid_columnconfigure(col, weight=1)
            card = ctk.CTkFrame(cards, fg_color=color,
                                corner_radius=14, height=104)
            card.grid(row=0, column=col, padx=5, sticky="ew")
            card.grid_propagate(False)

            ctk.CTkLabel(card, text=icon,
                         font=ctk.CTkFont(size=26)).pack(pady=(14, 0))
            lbl = ctk.CTkLabel(
                card, text="...",
                font=ctk.CTkFont(size=22, weight="bold"),
                text_color="#fffaf9",
            )
            lbl.pack()
            ctk.CTkLabel(
                card, text=label,
                font=ctk.CTkFont(size=11), text_color="#ddd",
            ).pack()
            self._stat_labels[key] = lbl

        # ── Son biletler ──────────────────────────────────────────────────────
        ctk.CTkLabel(
            self, text="Son Satılan Biletler",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=TXT, anchor="w",
        ).pack(anchor="w", padx=28, pady=(20, 6))

        # Tablo başlığı
        tick_hdr = ctk.CTkFrame(self, fg_color=CARD_BG,
                                corner_radius=10, height=36)
        tick_hdr.pack(fill="x", padx=28)
        tick_hdr.pack_propagate(False)
        for i, col in enumerate(["Film", "Salon", "Koltuk", "Müşteri"]):
            if i > 0:
                ctk.CTkFrame(
                    tick_hdr, width=1, fg_color="#2a4a6a", corner_radius=0,
                ).pack(side="left", fill="y", pady=4)
            ctk.CTkLabel(
                tick_hdr, text=col.upper(),
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color=PRIMARY, anchor="w",
            ).pack(side="left", padx=12, expand=True, fill="x")

        self._tickets_frame = ctk.CTkScrollableFrame(
            self, fg_color="#0a1828", corner_radius=10, height=200,
            scrollbar_button_color=BORDER,
        )
        self._tickets_frame.pack(fill="x", padx=28, pady=(2, 4))

        # ── Gelir özeti ───────────────────────────────────────────────────────
        rev_card = ctk.CTkFrame(self, fg_color=PANEL_BG, corner_radius=12)
        rev_card.pack(fill="x", padx=28, pady=10)
        ctk.CTkLabel(
            rev_card, text="💰  Film Bazlı Gelir",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=SECONDARY, anchor="w",
        ).pack(anchor="w", padx=16, pady=(12, 4))
        self._revenue_list = ctk.CTkScrollableFrame(
            rev_card, fg_color="transparent", height=110,
            scrollbar_button_color=BORDER,
        )
        self._revenue_list.pack(fill="x", padx=8, pady=(0, 12))

    # ── Refresh — paralel fetch ───────────────────────────────────────────────
    def refresh(self):
        if self._is_loading:
            return
        self._is_loading = True
        for lbl in self._stat_labels.values():
            lbl.configure(text="⏳")
        threading.Thread(target=self._fetch_all, daemon=True).start()

    def _fetch_all(self):
        stat_keys = list(self._stat_labels.keys())
        counts: dict = {}
        tickets_detail, revenues, errors = [], [], []

        def fetch_count(k):
            return k, len(self._services[k].get_all())

        with ThreadPoolExecutor(max_workers=len(stat_keys) + 2) as pool:
            count_futs = {pool.submit(fetch_count, k): k for k in stat_keys}
            tick_fut   = pool.submit(self._services["tickets"].get_with_details)
            rev_fut    = pool.submit(self._services["tickets"].get_revenue_by_movie)

            for fut in as_completed(count_futs):
                try:
                    k, v = fut.result()
                    counts[k] = v
                except Exception as e:
                    errors.append(str(e))
            try:
                tickets_detail = tick_fut.result()
            except Exception as e:
                errors.append(str(e))
            try:
                revenues = rev_fut.result()
            except Exception as e:
                errors.append(str(e))

        self.after(0, lambda: self._render(counts, tickets_detail, revenues, errors))

    def _render(self, counts, tickets, revenues, errors):
        self._is_loading = False

        for key, lbl in self._stat_labels.items():
            lbl.configure(text=str(counts.get(key, "—")))

        # Son biletler
        for w in self._tickets_frame.winfo_children():
            w.destroy()

        if tickets:
            for t in sorted(tickets, key=lambda x: x.get("purchase_time") or "",
                            reverse=True)[:10]:
                cust  = t.get("customers") or {}
                show  = t.get("showtimes")  or {}
                movie = (show.get("movies") or {}).get("title", "?")
                hall  = (show.get("halls")  or {}).get("name",  "?")
                name  = f"{cust.get('first_name','')} {cust.get('last_name','')}".strip()
                seat  = t.get("seats") or {}
                seat_lbl = f"{seat.get('row_letter','')}{seat.get('seat_number','')}"
                if seat.get("is_vip"):
                    seat_lbl += " ★"

                row = ctk.CTkFrame(
                    self._tickets_frame, fg_color="transparent", height=34)
                row.pack(fill="x", pady=1)
                row.pack_propagate(False)

                for i, txt in enumerate([movie, hall, seat_lbl, name]):
                    if i > 0:
                        ctk.CTkFrame(
                            row, width=1, fg_color="#2a4a6a", corner_radius=0,
                        ).pack(side="left", fill="y", pady=4)
                    ctk.CTkLabel(
                        row, text=txt,
                        font=ctk.CTkFont(size=11),
                        text_color=TXT_MUTED, anchor="w",
                    ).pack(side="left", padx=12, expand=True, fill="x")

        elif errors:
            ctk.CTkLabel(
                self._tickets_frame,
                text=f"Veri yüklenemedi: {errors[0]}",
                text_color="#ffb4ab",
            ).pack()

        # Gelir özeti
        for w in self._revenue_list.winfo_children():
            w.destroy()
        for item in sorted(revenues, key=lambda x: x["revenue"], reverse=True):
            row = ctk.CTkFrame(
                self._revenue_list, fg_color="transparent", height=30)
            row.pack(fill="x", pady=1)
            row.pack_propagate(False)
            ctk.CTkLabel(
                row, text=f"🎬  {item['title']}",
                font=ctk.CTkFont(size=12),
                text_color=TXT, anchor="w",
            ).pack(side="left", padx=8)
            ctk.CTkLabel(
                row, text=f"₺{item['revenue']:.2f}",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=SECONDARY, anchor="e",
            ).pack(side="right", padx=8)