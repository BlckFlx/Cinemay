import customtkinter as ctk
from datetime import datetime
from ui.pages.crud_base import CRUDPage
from ui.components.form_dialog import FormDialog, FormField
from models.models import Ticket
from services.services import (
    TicketService, ShowtimeService, SeatService, CustomerService
)

# Renk paleti
BG       = "#051424"
PANEL    = "#0d1c2d"
CARD     = "#122131"
BORDER   = "#273647"
PRIMARY  = "#ffb3b6"
ACCENT   = "#e11d48"
SECONDARY= "#ffb95f"
VIP_CLR  = "#533483"
TXT      = "#d4e4fa"
TXT_M    = "#e5bdbe"


class TicketsPage(CRUDPage):
    page_title = "🎟 Biletler"
    columns = ["ID", "Müşteri", "Film", "Salon",
               "Koltuk", "Seans Tarihi", "Fiyat (₺)", "Satış Zamanı"]

    def __init__(self, master, **kwargs):
        self._service          = TicketService()
        self._showtime_service = ShowtimeService()
        self._seat_service     = SeatService()
        self._customer_service = CustomerService()
        self._showtimes: list  = []
        self._customers: list  = []
        super().__init__(master, **kwargs)

    def _get_all(self):
        self._showtimes = self._showtime_service.get_all()
        self._customers = self._customer_service.get_all()
        return self._service.get_with_details()

    def _to_row_dict(self, obj) -> dict:
        if isinstance(obj, dict):
            cust  = obj.get("customers") or {}
            seat  = obj.get("seats")     or {}
            show  = obj.get("showtimes") or {}
            movie = (show.get("movies") or {}).get("title", "?")
            hall  = (show.get("halls")  or {}).get("name",  "?")
            seat_lbl = f"{seat.get('row_letter','')}{seat.get('seat_number','')}"
            if seat.get("is_vip"):
                seat_lbl += " ★"
            st = show.get("start_time", "")
            if isinstance(st, str) and "T" in st:
                try:
                    st = datetime.fromisoformat(st).strftime("%d.%m.%Y %H:%M")
                except Exception:
                    pass
            pt = obj.get("purchase_time", "")
            if isinstance(pt, str) and "T" in pt:
                try:
                    pt = datetime.fromisoformat(pt).strftime("%d.%m.%Y %H:%M")
                except Exception:
                    pass
            return {
                "ID": obj.get("ticket_id"),
                "Müşteri": f"{cust.get('first_name','')} {cust.get('last_name','')}".strip(),
                "Film": movie, "Salon": hall, "Koltuk": seat_lbl,
                "Seans Tarihi": st,
                "Fiyat (₺)": f"{float(show.get('price', 0)):.2f}",
                "Satış Zamanı": pt,
            }
        return {}

    def _customer_options(self):
        return [f"{c.customer_id} - {c.first_name} {c.last_name}"
                for c in self._customers] or ["—"]

    def _build_add_form(self):
        self._customers = self._customer_service.get_all()
        self._showtimes = self._showtime_service.get_all()
        SeatBookingDialog(
            self,
            customers=self._customers,
            showtimes=self._showtimes,
            seat_service=self._seat_service,
            ticket_service=self._service,
            on_done=self.refresh,
        )

    def _build_edit_form(self, row: dict):
        self._customers = self._customer_service.get_all()
        tid = row["ID"]
        obj = self._service.get_by_id(tid)
        if not obj:
            return
        fields = [FormField("customer_id", "Müşteri", field_type="dropdown",
                            options=self._customer_options(), required=True)]
        cur = next(
            (f"{c.customer_id} - {c.first_name} {c.last_name}"
             for c in self._customers if c.customer_id == obj.customer_id), "")
        FormDialog(self, "Bilet Müşterisini Güncelle", fields,
                   on_submit=lambda d: self._save_edit(tid, obj, d),
                   initial_data={"customer_id": cur})

    def _save_edit(self, tid, obj, data):
        obj.customer_id = int(data["customer_id"].split(" - ")[0])
        self._service.update(tid, obj)
        self.refresh()

    def _delete_record(self, row: dict) -> bool:
        return self._service.delete(row["ID"])


# ── Seat Booking Dialog — yeni tema ──────────────────────────────────────────

class SeatBookingDialog(ctk.CTkToplevel):
    """
    Adım adım bilet satın alma:
    1. Müşteri & seans seç
    2. Boş koltukları gör ve seç
    3. Satın al
    Tüm işlevler korundu, görsel dark cinema temasına getirildi.
    """

    def __init__(self, master, customers, showtimes,
                 seat_service, ticket_service, on_done):
        super().__init__(master)
        self.title("🎟  Bilet Satın Al")
        self.geometry("580x650")
        self.resizable(False, False)
        self.grab_set()
        self.configure(fg_color=BG)

        self.customers     = customers
        self.showtimes     = showtimes
        self.seat_service  = seat_service
        self.ticket_service= ticket_service
        self.on_done       = on_done

        self._selected_seat_id: int | None = None
        self._seat_buttons: dict = {}

        self._build()
        self._center()

    def _build(self):
        # Başlık
        hdr = ctk.CTkFrame(self, fg_color="#0a1828",
                            corner_radius=0, height=56)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        ctk.CTkLabel(
            hdr, text="Bilet Satın Al",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=PRIMARY,
        ).pack(side="left", padx=20, pady=16)

        # Form
        form = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=12)
        form.pack(fill="x", padx=20, pady=10)

        # Müşteri
        ctk.CTkLabel(form, text="Müşteri",
                     font=ctk.CTkFont(size=12), text_color=TXT_M,
                     anchor="w").pack(anchor="w", padx=14, pady=(12, 0))
        cust_opts = [f"{c.customer_id} - {c.first_name} {c.last_name}"
                     for c in self.customers]
        self._cust_var = ctk.StringVar(
            value=cust_opts[0] if cust_opts else "—")
        ctk.CTkOptionMenu(
            form, values=cust_opts, variable=self._cust_var,
            fg_color=CARD, button_color=ACCENT,
            button_hover_color="#c41038",
            dropdown_fg_color=PANEL, dropdown_text_color=TXT,
            text_color=TXT, corner_radius=8,
        ).pack(fill="x", padx=14, pady=4)

        # Seans
        ctk.CTkLabel(form, text="Seans",
                     font=ctk.CTkFont(size=12), text_color=TXT_M,
                     anchor="w").pack(anchor="w", padx=14, pady=(8, 0))
        show_opts = [
            f"{s.showtime_id} - "
            f"{s.start_time.strftime('%d.%m.%Y %H:%M') if s.start_time else '?'}"
            f"  |  ₺{s.price}"
            for s in self.showtimes
        ]
        self._show_var = ctk.StringVar(
            value=show_opts[0] if show_opts else "—")
        ctk.CTkOptionMenu(
            form, values=show_opts, variable=self._show_var,
            fg_color=CARD, button_color=ACCENT,
            button_hover_color="#c41038",
            dropdown_fg_color=PANEL, dropdown_text_color=TXT,
            text_color=TXT, corner_radius=8,
        ).pack(fill="x", padx=14, pady=4)

        ctk.CTkButton(
            form, text="Koltukları Göster →", height=38, corner_radius=8,
            fg_color=ACCENT, hover_color="#c41038",
            text_color="#fffaf9",
            command=self._load_seats,
        ).pack(pady=(4, 14))

        # Koltuk grid
        # Başlık + renk legend
        legend_row = ctk.CTkFrame(self, fg_color="transparent")
        legend_row.pack(fill="x", padx=20, pady=(0, 4))
        ctk.CTkLabel(legend_row, text="Koltuklar",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color=TXT, anchor="w").pack(side="left")
        for bg, fg, label in [
            ("#2a1a1a", "#5a3a3a", "Dolu"),
            ("#533483", TXT,       "VIP"),
            ("#122131", TXT,       "Boş"),
        ]:
            ctk.CTkLabel(legend_row, text=label,
                         font=ctk.CTkFont(size=10), text_color=fg,
                         fg_color=bg, corner_radius=4,
                         padx=6, pady=2).pack(side="right", padx=3)

        # Perde göstergesi
        screen_wrap = ctk.CTkFrame(self, fg_color="transparent")
        screen_wrap.pack(fill="x", padx=23, pady=(0, 2))
        ctk.CTkFrame(screen_wrap, height=5, corner_radius=3,
                     fg_color="#c8a96e").pack(fill="x")
        ctk.CTkLabel(screen_wrap, text="P E R D E",
                     font=ctk.CTkFont(size=9, weight="bold"),
                     text_color="#c8a96e").pack()

        self._seat_frame = ctk.CTkScrollableFrame(
            self, fg_color=CARD, corner_radius=12, height=160,
            scrollbar_button_color=BORDER,
        )
        self._seat_frame.pack(fill="x", padx=20, pady=6)

        ctk.CTkButton(
            self, text="✓  Satın Al", height=52, corner_radius=10,
            fg_color="#005142", hover_color="#006d56",
            text_color="#eefff7",
            font=ctk.CTkFont(size=15, weight="bold"),
            command=self._confirm,
        ).pack(side="bottom", fill="x", padx=20, pady=(10, 18))

        self._info_lbl = ctk.CTkLabel(
            self, text="", text_color=SECONDARY,
            font=ctk.CTkFont(size=12),
        )
        self._info_lbl.pack(side="bottom")

    def _load_seats(self):
        for w in self._seat_frame.winfo_children():
            w.destroy()
        self._seat_buttons.clear()
        self._selected_seat_id = None

        show_val    = self._show_var.get()
        showtime_id = int(show_val.split(" - ")[0])
        showtime    = next(
            (s for s in self.showtimes if s.showtime_id == showtime_id), None)
        if not showtime:
            return

        try:
            all_seats = self.seat_service.get_by_hall(showtime.hall_id)
            taken_ids = {t.seat_id for t in self.ticket_service.get_by_showtime(showtime_id)}
        except Exception as e:
            self._info_lbl.configure(text=f"Hata: {e}")
            return

        if not all_seats:
            ctk.CTkLabel(self._seat_frame,
                         text="Bu salonda koltuk bulunmuyor.",
                         text_color=TXT_M).pack()
            return

        TAKEN_CLR = "#7a1f1f"   # dolu koltuk — koyu kırmızı
        TAKEN_HVR = "#7a1f1f"   # hover yok (aynı renk)

        rows: dict = {}
        for seat in all_seats:
            rows.setdefault(seat.row_letter, []).append(seat)

        for row_letter, seats in sorted(rows.items()):
            rf = ctk.CTkFrame(self._seat_frame, fg_color="transparent")
            rf.pack(fill="x", pady=2)
            ctk.CTkLabel(rf, text=row_letter, width=16,
                         font=ctk.CTkFont(size=10, weight="bold"),
                         text_color=TXT_M).pack(side="left", padx=2)
            for seat in sorted(seats, key=lambda s: s.seat_number):
                is_taken = seat.seat_id in taken_ids
                if is_taken:
                    color = TAKEN_CLR
                    hover = TAKEN_HVR
                    cmd   = None
                else:
                    color = VIP_CLR if seat.is_vip else PANEL
                    hover = ACCENT
                    cmd   = lambda s=seat: self._select_seat(s)

                btn = ctk.CTkButton(
                    rf,
                    text=str(seat.seat_number),
                    width=32, height=28, corner_radius=6,
                    fg_color=color, hover_color=hover,
                    text_color=TXT,
                    font=ctk.CTkFont(size=10),
                    command=cmd,
                )
                btn.pack(side="left", padx=1)
                self._seat_buttons[seat.seat_id] = (btn, color)

    def _select_seat(self, seat):
        if self._selected_seat_id and \
                self._selected_seat_id in self._seat_buttons:
            btn, orig = self._seat_buttons[self._selected_seat_id]
            btn.configure(fg_color=orig)
        self._selected_seat_id = seat.seat_id
        btn, _ = self._seat_buttons[seat.seat_id]
        btn.configure(fg_color=ACCENT)
        self._info_lbl.configure(
            text=f"Seçili: {seat.label()}{'  (VIP ★)' if seat.is_vip else ''}")

    def _confirm(self):
        if not self._selected_seat_id:
            self._info_lbl.configure(text="⚠  Lütfen bir koltuk seçin.")
            return
        cust_id = int(self._cust_var.get().split(" - ")[0])
        show_id = int(self._show_var.get().split(" - ")[0])

        # Güvenlik: koltuk hâlâ boş mu kontrol et
        if self.ticket_service.is_seat_taken(show_id, self._selected_seat_id):
            self._info_lbl.configure(text="⚠  Bu koltuk başkası tarafından satın alındı.")
            self._load_seats()  # grid'i yenile
            return

        ticket  = Ticket(
            showtime_id=show_id,
            seat_id=self._selected_seat_id,
            customer_id=cust_id,
            purchase_time=datetime.now(),
        )
        try:
            self.ticket_service.create(ticket)
            self.on_done()
            self.destroy()
        except Exception as e:
            self._info_lbl.configure(text=f"Hata: {e}")

    def _center(self):
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        x = (self.winfo_screenwidth()  - w) // 2
        y = (self.winfo_screenheight() - h) // 2
        self.geometry(f"+{x}+{y}")