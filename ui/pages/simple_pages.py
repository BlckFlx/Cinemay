import customtkinter as ctk
from ui.pages.crud_base import CRUDPage
from ui.components.form_dialog import FormDialog, FormField
from models.models import Movie, Hall, Customer
from services.services import MovieService, HallService, CustomerService


# ══════════════════════════════════════════════════════════════════════════════
#  MOVIES PAGE
# ══════════════════════════════════════════════════════════════════════════════

class MoviesPage(CRUDPage):
    page_title = "🎬 Filmler"
    columns = ["ID", "Başlık", "Süre (dk)", "Vizyon Tarihi", "Açıklama"]

    def __init__(self, master, **kwargs):
        self._service = MovieService()
        super().__init__(master, **kwargs)

    def _get_all(self):
        return self._service.get_all()

    def _to_row_dict(self, obj: Movie) -> dict:
        return {
            "ID": obj.movie_id,
            "Başlık": obj.title,
            "Süre (dk)": obj.duration_minutes or "—",
            "Vizyon Tarihi": str(obj.release_date) if obj.release_date else "—",
            "Açıklama": (obj.description or "")[:60],
        }

    def _fields(self):
        return [
            FormField("title",            "Başlık",          required=True),
            FormField("description",      "Açıklama",        field_type="textarea"),
            FormField("duration_minutes", "Süre (dakika)",   placeholder="120"),
            FormField("release_date",     "Vizyon Tarihi",   placeholder="2024-01-15"),
        ]

    def _build_add_form(self):
        FormDialog(
            self, "Yeni Film Ekle", self._fields(),
            on_submit=self._save_new,
        )

    def _build_edit_form(self, row: dict):
        obj = self._service.get_by_id(row["ID"])
        if not obj:
            return
        init = {
            "title": obj.title,
            "description": obj.description,
            "duration_minutes": obj.duration_minutes,
            "release_date": str(obj.release_date) if obj.release_date else "",
        }
        FormDialog(
            self, "Film Düzenle", self._fields(),
            on_submit=lambda d: self._save_edit(row["ID"], d),
            initial_data=init,
        )

    def _save_new(self, data: dict):
        from datetime import date
        if data.get("release_date"):
            try:
                data["release_date"] = date.fromisoformat(data["release_date"])
            except ValueError:
                data["release_date"] = None
        if data.get("duration_minutes"):
            try:
                data["duration_minutes"] = int(data["duration_minutes"])
            except ValueError:
                data["duration_minutes"] = None
        self._service.create(Movie.from_dict(data))
        self.refresh()

    def _save_edit(self, record_id: int, data: dict):
        from datetime import date
        if data.get("release_date"):
            try:
                data["release_date"] = date.fromisoformat(data["release_date"])
            except ValueError:
                data["release_date"] = None
        if data.get("duration_minutes"):
            try:
                data["duration_minutes"] = int(data["duration_minutes"])
            except ValueError:
                data["duration_minutes"] = None
        self._service.update(record_id, Movie.from_dict(data))
        self.refresh()

    def _delete_record(self, row: dict) -> bool:
        return self._service.delete(row["ID"])


# ══════════════════════════════════════════════════════════════════════════════
#  HALLS PAGE
# ══════════════════════════════════════════════════════════════════════════════

class HallsPage(CRUDPage):
    page_title = "🎭 Salonlar"
    columns = ["ID", "İsim", "Toplam Koltuk"]

    def __init__(self, master, **kwargs):
        self._service = HallService()
        super().__init__(master, **kwargs)

    def _get_all(self):
        return self._service.get_all()

    def _to_row_dict(self, obj: Hall) -> dict:
        return {
            "ID": obj.hall_id,
            "İsim": obj.name,
            "Toplam Koltuk": obj.total_seats,
        }

    def _fields(self):
        return [
            FormField("name",        "Salon Adı",      required=True),
            FormField("total_seats", "Toplam Koltuk",  required=True, placeholder="100"),
        ]

    def _build_add_form(self):
        FormDialog(self, "Yeni Salon Ekle", self._fields(), on_submit=self._save_new)

    def _build_edit_form(self, row: dict):
        obj = self._service.get_by_id(row["ID"])
        if not obj:
            return
        FormDialog(
            self, "Salon Düzenle", self._fields(),
            on_submit=lambda d: self._save_edit(row["ID"], d),
            initial_data={"name": obj.name, "total_seats": obj.total_seats},
        )

    def _save_new(self, data: dict):
        data["total_seats"] = int(data.get("total_seats") or 0)
        self._service.create(Hall.from_dict(data))
        self.refresh()

    def _save_edit(self, record_id: int, data: dict):
        data["total_seats"] = int(data.get("total_seats") or 0)
        self._service.update(record_id, Hall.from_dict(data))
        self.refresh()

    def _delete_record(self, row: dict) -> bool:
        return self._service.delete(row["ID"])


# ══════════════════════════════════════════════════════════════════════════════
#  CUSTOMERS PAGE
# ══════════════════════════════════════════════════════════════════════════════

class CustomersPage(CRUDPage):
    page_title = "👥 Müşteriler"
    columns = ["ID", "Ad", "Soyad", "E-posta", "Telefon"]

    def __init__(self, master, **kwargs):
        self._service = CustomerService()
        super().__init__(master, **kwargs)

    def _get_all(self):
        return self._service.get_all()

    def _to_row_dict(self, obj: Customer) -> dict:
        return {
            "ID": obj.customer_id,
            "Ad": obj.first_name,
            "Soyad": obj.last_name,
            "E-posta": obj.email,
            "Telefon": obj.phone_number or "—",
        }

    def _fields(self):
        return [
            FormField("first_name",   "Ad",       required=True),
            FormField("last_name",    "Soyad",    required=True),
            FormField("email",        "E-posta",  required=True),
            FormField("phone_number", "Telefon",  placeholder="+90 5xx xxx xxxx"),
        ]

    def _build_add_form(self):
        FormDialog(self, "Yeni Müşteri Ekle", self._fields(), on_submit=self._save_new)

    def _build_edit_form(self, row: dict):
        obj = self._service.get_by_id(row["ID"])
        if not obj:
            return
        FormDialog(
            self, "Müşteri Düzenle", self._fields(),
            on_submit=lambda d: self._save_edit(row["ID"], d),
            initial_data={
                "first_name": obj.first_name,
                "last_name": obj.last_name,
                "email": obj.email,
                "phone_number": obj.phone_number,
            },
        )

    def _save_new(self, data: dict):
        self._service.create(Customer.from_dict(data))
        self.refresh()

    def _save_edit(self, record_id: int, data: dict):
        self._service.update(record_id, Customer.from_dict(data))
        self.refresh()

    def _delete_record(self, row: dict) -> bool:
        return self._service.delete(row["ID"])