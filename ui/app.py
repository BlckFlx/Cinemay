import customtkinter as ctk
from ui.components.sidebar import Sidebar
from ui.pages.dashboard import DashboardPage
from ui.pages.simple_pages import MoviesPage, HallsPage, CustomersPage
from ui.pages.seats_page import SeatsPage
from ui.pages.showtimes_page import ShowtimesPage
from ui.pages.tickets_page import TicketsPage

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


class App(ctk.CTk):
    """Ana uygulama penceresi — dark cinema teması."""

    def __init__(self):
        super().__init__()
        self.title("Cinemay – Box Office Management")
        self.geometry("1380x820")
        self.minsize(1100, 680)
        self.configure(fg_color="#051424")   # background

        self._pages: dict = {}
        self._current_page = None
        self._build()
        self._navigate("dashboard")

    def _build(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ── Sidebar (240 px) ──────────────────────────────────────────────────
        self._sidebar = Sidebar(self, on_navigate=self._navigate)
        self._sidebar.grid(row=0, column=0, sticky="nsew")

        # ── İnce ayraç çizgisi ────────────────────────────────────────────────
        sep = ctk.CTkFrame(self, width=1, fg_color="#1c2b3c", corner_radius=0)
        sep.grid(row=0, column=0, sticky="nse")

        # ── İçerik alanı ──────────────────────────────────────────────────────
        self._content = ctk.CTkFrame(
            self, fg_color="#051424", corner_radius=0)
        self._content.grid(row=0, column=1, sticky="nsew")
        self._content.grid_rowconfigure(0, weight=1)
        self._content.grid_columnconfigure(0, weight=1)

        # Tüm sayfaları ön yükle
        page_classes = {
            "dashboard": DashboardPage,
            "movies":    MoviesPage,
            "halls":     HallsPage,
            "seats":     SeatsPage,
            "showtimes": ShowtimesPage,
            "customers": CustomersPage,
            "tickets":   TicketsPage,
        }
        for key, cls in page_classes.items():
            page = cls(self._content)
            page.grid(row=0, column=0, sticky="nsew")
            page.grid_remove()
            self._pages[key] = page

    def _navigate(self, page_key: str):
        if self._current_page:
            self._current_page.grid_remove()

        page = self._pages.get(page_key)
        if page is None:
            return

        page.grid()
        self._current_page = page
        self._sidebar.set_active(page_key)

        if hasattr(page, "refresh"):
            try:
                page.refresh()
            except Exception as e:
                print(f"[{page_key}] refresh error: {e}")