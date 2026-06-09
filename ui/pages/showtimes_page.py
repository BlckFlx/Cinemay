import customtkinter as ctk
from ui.pages.crud_base import CRUDPage
from ui.components.form_dialog import FormDialog, FormField
from models.models import Showtime
from services.services import ShowtimeService, MovieService, HallService
from datetime import datetime


class ShowtimesPage(CRUDPage):
    page_title = "📅 Seanslar"
    columns = ["ID", "Film", "Salon", "Başlangıç", "Fiyat (₺)"]

    def __init__(self, master, **kwargs):
        self._service = ShowtimeService()
        self._movie_service = MovieService()
        self._hall_service = HallService()
        self._movies: list = []
        self._halls: list = []
        self._raw_data: list = []
        super().__init__(master, **kwargs)

    def _get_all(self):
        self._movies = self._movie_service.get_all()
        self._halls = self._hall_service.get_all()
        self._raw_data = self._service.get_with_details()
        # Wrap raw dicts in dummy objects for _to_row_dict
        return self._raw_data

    def _to_row_dict(self, obj) -> dict:
        if isinstance(obj, dict):
            movie_title = (obj.get("movies") or {}).get("title", "?")
            hall_name = (obj.get("halls") or {}).get("name", "?")
            st = obj.get("start_time", "")
            if isinstance(st, str) and "T" in st:
                try:
                    st = datetime.fromisoformat(st).strftime("%d.%m.%Y %H:%M")
                except Exception:
                    pass
            return {
                "ID": obj.get("showtime_id"),
                "Film": movie_title,
                "Salon": hall_name,
                "Başlangıç": st,
                "Fiyat (₺)": f"{float(obj.get('price', 0)):.2f}",
            }
        return {}

    def _movie_options(self):
        return [f"{m.movie_id} - {m.title}" for m in self._movies] or ["—"]

    def _hall_options(self):
        return [f"{h.hall_id} - {h.name}" for h in self._halls] or ["—"]

    def _fields(self):
        return [
            FormField("movie_id",   "Film",            field_type="dropdown", options=self._movie_options(), required=True),
            FormField("hall_id",    "Salon",           field_type="dropdown", options=self._hall_options(),  required=True),
            FormField("start_time", "Başlangıç", field_type="datetime",  required=True, placeholder="2024-06-15T20:30:00"),
            FormField("price",      "Fiyat (₺)",       required=True, placeholder="75.00"),
        ]

    def _parse_id(self, val: str) -> int:
        return int(val.split(" - ")[0])

    def _build_add_form(self):
        # _get_all zaten yüklüyor; cache boşsa çek
        if not self._movies:
            self._movies = self._movie_service.get_all()
        if not self._halls:
            self._halls = self._hall_service.get_all()
        FormDialog(self, "Yeni Seans Ekle", self._fields(), on_submit=self._save_new)

    def _build_edit_form(self, row: dict):
        obj = self._service.get_by_id(row["ID"])
        if not obj:
            return
        movie_label = next(
            (f"{m.movie_id} - {m.title}" for m in self._movies if m.movie_id == obj.movie_id), ""
        )
        hall_label = next(
            (f"{h.hall_id} - {h.name}" for h in self._halls if h.hall_id == obj.hall_id), ""
        )
        init = {
            "movie_id": movie_label,
            "hall_id": hall_label,
            "start_time": obj.start_time.isoformat(),
            "price": str(obj.price),
        }
        FormDialog(
            self, "Seans Düzenle", self._fields(),
            on_submit=lambda d: self._save_edit(row["ID"], d),
            initial_data=init,
        )

    def _save_new(self, data: dict):
        data["movie_id"] = self._parse_id(data["movie_id"])
        data["hall_id"] = self._parse_id(data["hall_id"])
        data["price"] = float(data.get("price") or 0)
        try:
            data["start_time"] = datetime.fromisoformat(data["start_time"])
        except ValueError:
            data["start_time"] = datetime.now()
        self._service.create(Showtime.from_dict(data))
        self.refresh()

    def _save_edit(self, record_id: int, data: dict):
        data["movie_id"] = self._parse_id(data["movie_id"])
        data["hall_id"] = self._parse_id(data["hall_id"])
        data["price"] = float(data.get("price") or 0)
        try:
            data["start_time"] = datetime.fromisoformat(data["start_time"])
        except ValueError:
            data["start_time"] = datetime.now()
        self._service.update(record_id, Showtime.from_dict(data))
        self.refresh()

    def _delete_record(self, row: dict) -> bool:
        return self._service.delete(row["ID"])