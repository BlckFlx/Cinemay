from typing import TypeVar, Generic, Type, List, Optional, Any
from config.supabase_client import get_client
import time

T = TypeVar("T")


class BaseService(Generic[T]):
    """
    Tüm servisler için generic CRUD base class.
    Alt sınıflar: table_name, model_class ve primary_key tanımlamalıdır.
    """

    table_name: str = ""
    model_class: Type[T] = None
    primary_key: str = "id"

    def _db(self):
        return get_client().table(self.table_name)

    @staticmethod
    def _execute_with_retry(callable, retries=3, delay=1.0):
        """
        Supabase sorgusunu tekrar dene (rate limit / bağlantı kopması durumunda).
        """
        last_err = None
        for attempt in range(1, retries + 1):
            try:
                return callable()
            except Exception as e:
                last_err = e
                err_msg = str(e).lower()
                # Sadece bağlantı/HTTP hatalarında retry yap
                if any(k in err_msg for k in ["server disconnected", "remoteprotocolerror", "timeout", "connection"]):
                    if attempt < retries:
                        print(f"[RETRY {attempt}/{retries}] {e} — {delay}s bekleniyor...")
                        time.sleep(delay)
                        continue
                raise
        raise last_err

    # ── READ ──────────────────────────────────────────────────────────────────

    def get_all(self) -> List[T]:
        response = self._execute_with_retry(lambda: self._db().select("*").execute())
        return [self.model_class.from_dict(row) for row in response.data]

    def get_by_id(self, record_id: int) -> Optional[T]:
        response = self._execute_with_retry(
            lambda: self._db().select("*").eq(self.primary_key, record_id).execute()
        )
        if response.data:
            return self.model_class.from_dict(response.data[0])
        return None

    def search(self, column: str, value: Any) -> List[T]:
        response = self._execute_with_retry(
            lambda: self._db().select("*").eq(column, value).execute()
        )
        return [self.model_class.from_dict(row) for row in response.data]

    # ── CREATE ────────────────────────────────────────────────────────────────

    def create(self, obj: T) -> T:
        data = obj.to_dict()
        data.pop(self.primary_key, None)  # DB otomatik üretsin
        response = self._execute_with_retry(lambda: self._db().insert(data).execute())
        return self.model_class.from_dict(response.data[0])

    # ── UPDATE ────────────────────────────────────────────────────────────────

    def update(self, record_id: int, obj: T) -> T:
        data = obj.to_dict()
        data.pop(self.primary_key, None)
        response = self._execute_with_retry(
            lambda: self._db().update(data).eq(self.primary_key, record_id).execute()
        )
        return self.model_class.from_dict(response.data[0])

    # ── DELETE ────────────────────────────────────────────────────────────────

    def delete(self, record_id: int) -> bool:
        response = self._execute_with_retry(
            lambda: self._db().delete().eq(self.primary_key, record_id).execute()
        )
        return len(response.data) > 0