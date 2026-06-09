import customtkinter as ctk
from ui.pages.crud_base import CRUDPage
from ui.components.form_dialog import FormDialog, FormField
from models.models import Seat
from services.services import SeatService, HallService


class SeatsPage(CRUDPage):
    page_title = "💺 Koltuklar"
    columns = ["ID", "Salon", "Sıra", "Numara", "VIP"]

    def __init__(self, master, **kwargs):
        self._service = SeatService()
        self._hall_service = HallService()
        self._halls: list = []
        super().__init__(master, **kwargs)
        self._load_halls()

    def _load_halls(self):
        try:
            self._halls = self._hall_service.get_all()
        except Exception:
            self._halls = []

    def _get_all(self):
        self._load_halls()   # Her refresh'te salonları güncelle
        return self._service.get_all()

    def _to_row_dict(self, obj: Seat) -> dict:
        hall_name = next(
            (h.name for h in self._halls if h.hall_id == obj.hall_id), str(obj.hall_id)
        )
        return {
            "ID": obj.seat_id,
            "Salon": hall_name,
            "Sıra": obj.row_letter,
            "Numara": obj.seat_number,
            "VIP": "✓" if obj.is_vip else "✗",
        }

    def _hall_options(self):
        return [f"{h.hall_id} - {h.name}" for h in self._halls] or ["—"]

    def _fields(self):
        return [
            FormField("hall_id",     "Salon",       field_type="dropdown", options=self._hall_options(), required=True),
            FormField("row_letter",  "Sıra Harfi",  required=True, placeholder="A"),
            FormField("seat_number", "Koltuk No",   required=True, placeholder="1"),
            FormField("is_vip",      "VIP Koltuk",  field_type="checkbox"),
        ]

    def _parse_hall_id(self, val: str) -> int:
        return int(val.split(" - ")[0])

    def _build_add_form(self):
        self._load_halls()
        FormDialog(self, "Yeni Koltuk Ekle", self._fields(), on_submit=self._save_new)

    def _build_edit_form(self, row: dict):
        obj = self._service.get_by_id(row["ID"])
        if not obj:
            return
        hall_label = next(
            (f"{h.hall_id} - {h.name}" for h in self._halls if h.hall_id == obj.hall_id),
            str(obj.hall_id),
        )
        init = {
            "hall_id": hall_label,
            "row_letter": obj.row_letter,
            "seat_number": obj.seat_number,
            "is_vip": obj.is_vip,
        }
        FormDialog(
            self, "Koltuk Düzenle", self._fields(),
            on_submit=lambda d: self._save_edit(row["ID"], d),
            initial_data=init,
        )

    def _save_new(self, data: dict):
        data["hall_id"] = self._parse_hall_id(data["hall_id"])
        data["seat_number"] = int(data.get("seat_number") or 0)
        self._service.create(Seat.from_dict(data))
        self.refresh()

    def _save_edit(self, record_id: int, data: dict):
        data["hall_id"] = self._parse_hall_id(data["hall_id"])
        data["seat_number"] = int(data.get("seat_number") or 0)
        self._service.update(record_id, Seat.from_dict(data))
        self.refresh()

    def _delete_record(self, row: dict) -> bool:
        return self._service.delete(row["ID"])