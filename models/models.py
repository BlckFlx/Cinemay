from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime, date


@dataclass
class Customer:
    first_name: str
    last_name: str
    email: str
    phone_number: Optional[str] = None
    customer_id: Optional[int] = None

    @classmethod
    def from_dict(cls, data: dict) -> "Customer":
        return cls(
            customer_id=data.get("customer_id"),
            first_name=data.get("first_name", ""),
            last_name=data.get("last_name", ""),
            email=data.get("email", ""),
            phone_number=data.get("phone_number"),
        )

    def to_dict(self) -> dict:
        d = {
            "first_name": self.first_name,
            "last_name": self.last_name,
            "email": self.email,
            "phone_number": self.phone_number,
        }
        if self.customer_id is not None:
            d["customer_id"] = self.customer_id
        return d

    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"


@dataclass
class Movie:
    title: str
    description: Optional[str] = None
    duration_minutes: Optional[int] = None
    release_date: Optional[date] = None
    movie_id: Optional[int] = None

    @classmethod
    def from_dict(cls, data: dict) -> "Movie":
        rd = data.get("release_date")
        if isinstance(rd, str):
            try:
                rd = date.fromisoformat(rd)
            except ValueError:
                rd = None
        return cls(
            movie_id=data.get("movie_id"),
            title=data.get("title", ""),
            description=data.get("description"),
            duration_minutes=data.get("duration_minutes"),
            release_date=rd,
        )

    def to_dict(self) -> dict:
        d = {
            "title": self.title,
            "description": self.description,
            "duration_minutes": self.duration_minutes,
            "release_date": self.release_date.isoformat() if self.release_date else None,
        }
        if self.movie_id is not None:
            d["movie_id"] = self.movie_id
        return d


@dataclass
class Hall:
    name: str
    total_seats: int
    hall_id: Optional[int] = None

    @classmethod
    def from_dict(cls, data: dict) -> "Hall":
        return cls(
            hall_id=data.get("hall_id"),
            name=data.get("name", ""),
            total_seats=data.get("total_seats", 0),
        )

    def to_dict(self) -> dict:
        d = {"name": self.name, "total_seats": self.total_seats}
        if self.hall_id is not None:
            d["hall_id"] = self.hall_id
        return d


@dataclass
class Seat:
    hall_id: int
    row_letter: str
    seat_number: int
    is_vip: bool = False
    seat_id: Optional[int] = None

    @classmethod
    def from_dict(cls, data: dict) -> "Seat":
        return cls(
            seat_id=data.get("seat_id"),
            hall_id=data.get("hall_id"),
            row_letter=data.get("row_letter", ""),
            seat_number=data.get("seat_number", 0),
            is_vip=data.get("is_vip", False),
        )

    def to_dict(self) -> dict:
        d = {
            "hall_id": self.hall_id,
            "row_letter": self.row_letter,
            "seat_number": self.seat_number,
            "is_vip": self.is_vip,
        }
        if self.seat_id is not None:
            d["seat_id"] = self.seat_id
        return d

    def label(self) -> str:
        return f"{self.row_letter}{self.seat_number}{'★' if self.is_vip else ''}"


@dataclass
class Showtime:
    movie_id: int
    hall_id: int
    start_time: datetime
    price: float
    showtime_id: Optional[int] = None

    @classmethod
    def from_dict(cls, data: dict) -> "Showtime":
        st = data.get("start_time")
        if isinstance(st, str):
            try:
                st = datetime.fromisoformat(st)
            except ValueError:
                st = datetime.now()
        return cls(
            showtime_id=data.get("showtime_id"),
            movie_id=data.get("movie_id"),
            hall_id=data.get("hall_id"),
            start_time=st,
            price=float(data.get("price", 0)),
        )

    def to_dict(self) -> dict:
        d = {
            "movie_id": self.movie_id,
            "hall_id": self.hall_id,
            "start_time": self.start_time.isoformat(),
            "price": self.price,
        }
        if self.showtime_id is not None:
            d["showtime_id"] = self.showtime_id
        return d


@dataclass
class Ticket:
    showtime_id: int
    seat_id: int
    customer_id: int
    purchase_time: Optional[datetime] = None
    ticket_id: Optional[int] = None

    @classmethod
    def from_dict(cls, data: dict) -> "Ticket":
        pt = data.get("purchase_time")
        if isinstance(pt, str):
            try:
                pt = datetime.fromisoformat(pt)
            except ValueError:
                pt = None
        return cls(
            ticket_id=data.get("ticket_id"),
            showtime_id=data.get("showtime_id"),
            seat_id=data.get("seat_id"),
            customer_id=data.get("customer_id"),
            purchase_time=pt,
        )

    def to_dict(self) -> dict:
        d = {
            "showtime_id": self.showtime_id,
            "seat_id": self.seat_id,
            "customer_id": self.customer_id,
        }
        if self.purchase_time:
            d["purchase_time"] = self.purchase_time.isoformat()
        if self.ticket_id is not None:
            d["ticket_id"] = self.ticket_id
        return d