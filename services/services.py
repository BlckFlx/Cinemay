from typing import List, Optional
from models.models import Customer, Movie, Hall, Seat, Showtime, Ticket
from services.base_service import BaseService
from config.supabase_client import get_client


# ── CUSTOMER SERVICE ──────────────────────────────────────────────────────────

class CustomerService(BaseService[Customer]):
    table_name = "customers"
    model_class = Customer
    primary_key = "customer_id"

    def find_by_email(self, email: str) -> Optional[Customer]:
        results = self.search("email", email)
        return results[0] if results else None

    def search_by_name(self, query: str) -> List[Customer]:
        response = (
            get_client()
            .table(self.table_name)
            .select("*")
            .or_(f"first_name.ilike.%{query}%,last_name.ilike.%{query}%")
            .execute()
        )
        return [Customer.from_dict(r) for r in response.data]


# ── MOVIE SERVICE ─────────────────────────────────────────────────────────────

class MovieService(BaseService[Movie]):
    table_name = "movies"
    model_class = Movie
    primary_key = "movie_id"

    def search_by_title(self, query: str) -> List[Movie]:
        response = (
            get_client()
            .table(self.table_name)
            .select("*")
            .ilike("title", f"%{query}%")
            .execute()
        )
        return [Movie.from_dict(r) for r in response.data]


# ── HALL SERVICE ──────────────────────────────────────────────────────────────

class HallService(BaseService[Hall]):
    table_name = "halls"
    model_class = Hall
    primary_key = "hall_id"


# ── SEAT SERVICE ──────────────────────────────────────────────────────────────

class SeatService(BaseService[Seat]):
    table_name = "seats"
    model_class = Seat
    primary_key = "seat_id"

    def get_by_hall(self, hall_id: int) -> List[Seat]:
        return self.search("hall_id", hall_id)

    def get_vip_seats(self, hall_id: int) -> List[Seat]:
        response = (
            get_client()
            .table(self.table_name)
            .select("*")
            .eq("hall_id", hall_id)
            .eq("is_vip", True)
            .execute()
        )
        return [Seat.from_dict(r) for r in response.data]

    def get_available_seats(self, showtime_id: int, hall_id: int) -> List[Seat]:
        """Bir seans için dolu olmayan koltukları döndürür."""
        taken_resp = (
            get_client()
            .table("tickets")
            .select("seat_id")
            .eq("showtime_id", showtime_id)
            .execute()
        )
        taken_ids = {row["seat_id"] for row in taken_resp.data}
        all_seats = self.get_by_hall(hall_id)
        return [s for s in all_seats if s.seat_id not in taken_ids]


# ── SHOWTIME SERVICE ──────────────────────────────────────────────────────────

class ShowtimeService(BaseService[Showtime]):
    table_name = "showtimes"
    model_class = Showtime
    primary_key = "showtime_id"

    def get_by_movie(self, movie_id: int) -> List[Showtime]:
        return self.search("movie_id", movie_id)

    def get_by_hall(self, hall_id: int) -> List[Showtime]:
        return self.search("hall_id", hall_id)

    def get_with_details(self) -> List[dict]:
        """movie title ve hall name ile birlikte seansları getirir (JOIN)."""
        response = (
            get_client()
            .table(self.table_name)
            .select("*, movies(title), halls(name)")
            .execute()
        )
        return response.data


# ── TICKET SERVICE ────────────────────────────────────────────────────────────

class TicketService(BaseService[Ticket]):
    table_name = "tickets"
    model_class = Ticket
    primary_key = "ticket_id"

    def get_by_customer(self, customer_id: int) -> List[Ticket]:
        return self.search("customer_id", customer_id)

    def get_by_showtime(self, showtime_id: int) -> List[Ticket]:
        return self.search("showtime_id", showtime_id)

    def is_seat_taken(self, showtime_id: int, seat_id: int) -> bool:
        response = (
            get_client()
            .table(self.table_name)
            .select("ticket_id")
            .eq("showtime_id", showtime_id)
            .eq("seat_id", seat_id)
            .execute()
        )
        return len(response.data) > 0

    def get_with_details(self) -> List[dict]:
        """Tüm biletleri ilişkili verilerle birlikte getirir."""
        response = (
            get_client()
            .table(self.table_name)
            .select(
                "*, "
                "customers(first_name, last_name, email), "
                "seats(row_letter, seat_number, is_vip), "
                "showtimes(start_time, price, movies(title), halls(name))"
            )
            .execute()
        )
        return response.data

    def get_revenue_by_movie(self) -> List[dict]:
        """Her film için toplam gelir."""
        response = (
            get_client()
            .table(self.table_name)
            .select("showtimes(price, movies(title))")
            .execute()
        )
        revenue: dict = {}
        for row in response.data:
            st = row.get("showtimes", {}) or {}
            movie = (st.get("movies") or {}).get("title", "Bilinmiyor")
            price = float(st.get("price") or 0)
            revenue[movie] = revenue.get(movie, 0) + price
        return [{"title": k, "revenue": v} for k, v in revenue.items()]