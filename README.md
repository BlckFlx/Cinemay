# 🎬 Cinemay
**Box Office Management System**

> Onur Kuday · 24640140020

---

## İçindekiler

1. [Genel Bakış](#1-genel-bakış)
2. [Kurulum](#2-kurulum)
3. [Proje Yapısı](#3-proje-yapısı)
4. [Dosya Açıklamaları](#4-dosya-açıklamaları)
5. [Veritabanı Mimarisi](#5-veritabanı-mimarisi)
6. [Mimari Kararlar](#6-mimari-kararlar)
7. [Renk Paleti](#7-renk-paleti)

---

## 1. Genel Bakış

Cinemay, **Python** ve **CustomTkinter** ile geliştirilmiş masaüstü bir sinema yönetim uygulamasıdır. Veritabanı olarak **Supabase (PostgreSQL)** kullanır ve internet bağlantısı gerektiren bir yapıda çalışır. Arayüz tamamen Türkçe olup koyu sinema temasıyla tasarlanmıştır.

Uygulama; film kataloğu, salon ve koltuk yönetimi, seans planlama, müşteri kaydı ve bilet satışını tek bir masaüstü penceresi üzerinden yönetmeye olanak tanır.

### Öne Çıkan Özellikler

- **Paralel veri çekimi** — Dashboard, `ThreadPoolExecutor` ile tüm istatistikleri eş zamanlı yükler
- **Retry mekanizması** — Supabase bağlantı hatalarında 3 kez otomatik yeniden deneme
- **Canlı arama** — Tabloda yazarken anlık filtreleme (cache üzerinde çalışır, ek sorgu açmaz)
- **Quick Book** — Tek tıkla Biletler sayfasına gidip satın alma diyaloğunu açar
- **Koltuk haritası** — Perde göstergesi, VIP / boş / dolu renk ayrımı
- **İkili güvenlik kontrolü** — Koltuk seçiminde hem görsel kilitme hem sunucu tarafı `is_seat_taken` kontrolü

---

## 2. Kurulum

### Gereksinimler

| Paket | Versiyon | Açıklama |
|---|---|---|
| `supabase` | 2.10.0 | Supabase Python istemcisi |
| `python-dotenv` | 1.0.1 | `.env` dosyasını okur |
| `customtkinter` | 5.2.2 | Modern Tkinter arayüz kütüphanesi |
| `Pillow` | 12.1.1 | Görüntü desteği (CTk için) |

### Adım Adım

**1. Depoyu klonlayın veya zip'i açın**
```bash
git clone <repo-url>
# veya
unzip Cinemay.zip
```

**2. Bağımlılıkları yükleyin**
```bash
pip install -r requirements.txt
```

**3. `.env` dosyasını oluşturun**
```env
SUPABASE_URL=https://cfqztuotwilxkgrbqvjz.supabase.co
SUPABASE_KEY=<anon-key>
```

**4. Uygulamayı başlatın**
```bash
python main.py
```

---

## 3. Proje Yapısı

Proje, sorumlulukların net ayrıldığı katmanlı bir mimari kullanır:

```
Cinemay/
├── main.py                     # Giriş noktası — App'i başlatır
├── requirements.txt            # Bağımlılıklar
├── .env                        # Supabase kimlik bilgileri (git'e eklenmez)
│
├── config/
│   └── supabase_client.py      # Singleton Supabase bağlantısı
│
├── models/
│   └── models.py               # Veri modelleri (dataclass)
│
├── services/
│   ├── base_service.py         # Generic CRUD + retry mekanizması
│   └── services.py             # Tabloya özel servisler
│
└── ui/
    ├── app.py                  # Ana pencere, sayfa yönlendirme
    ├── components/
    │   ├── sidebar.py          # Sol navigasyon, Quick Book
    │   ├── table_widget.py     # Yeniden kullanılabilir tablo bileşeni
    │   └── form_dialog.py      # CRUD form diyaloğu
    └── pages/
        ├── dashboard.py        # İstatistikler ve son biletler
        ├── crud_base.py        # Tüm CRUD sayfaları için temel sınıf
        ├── simple_pages.py     # Filmler, Salonlar, Müşteriler
        ├── seats_page.py       # Koltuk yönetimi
        ├── showtimes_page.py   # Seans yönetimi
        └── tickets_page.py     # Bilet satışı ve koltuk haritası
```

---

## 4. Dosya Açıklamaları

### `main.py`

Uygulamanın başlangıç noktasıdır. `sys.path`'e proje kökünü ekler (modül importlarının doğru çalışması için), ardından `App` sınıfını örnekleyip `mainloop()` ile çalıştırır. Burada iş mantığı yoktur.

---

### `config/supabase_client.py`

Singleton desenini uygular. İlk çağrıda `.env`'den `SUPABASE_URL` ve `SUPABASE_KEY` okuyarak Supabase istemcisini oluşturur; sonraki çağrılarda mevcut istemciyi döndürür. Bu sayede uygulama boyunca tek bir bağlantı nesnesi kullanılır.

---

### `models/models.py`

6 adet Python `dataclass` barındırır: `Customer`, `Movie`, `Hall`, `Seat`, `Showtime`, `Ticket`.

Her model iki metoda sahiptir:
- `from_dict(data)` — Supabase'den gelen ham dict'i modele dönüştürür
- `to_dict()` — Modeli Supabase'e gönderilecek dict'e dönüştürür

Otomatik üretilen ID alanları `to_dict()` içinde opsiyonel tutulur; `create()` çağrısında ID gönderilmez, veritabanı kendi üretir.

---

### `services/base_service.py`

`Generic[T]` mirasını kullanan `BaseService` sınıfı, tüm tablolara ortak CRUD metodlarını sağlar:

| Metod | Açıklama |
|---|---|
| `get_all()` | Tablonun tüm kayıtlarını döndürür |
| `get_by_id(id)` | PK ile tekil kayıt getirir |
| `search(column, value)` | Belirli sütunda eşitlik araması yapar |
| `create(obj)` | Yeni kayıt ekler, oluşturulan kaydı döndürür |
| `update(id, obj)` | Kaydı günceller |
| `delete(id)` | Kaydı siler |

`_execute_with_retry()` metodu; bağlantı kopması, timeout veya `RemoteProtocolError` durumunda sorguyu 3 kez tekrar dener. Diğer hata türlerinde doğrudan fırlatır.

---

### `services/services.py`

`BaseService`'ten türeyen 6 servis sınıfı içerir. Her sınıf yalnızca `table_name`, `model_class` ve `primary_key` tanımlar; genel CRUD zaten base'den gelir.

**Özel metodlar:**

| Servis | Metod | Açıklama |
|---|---|---|
| `CustomerService` | `find_by_email(email)` | Email ile tekil müşteri arar |
| `CustomerService` | `search_by_name(query)` | Ad/soyadında `ilike` araması yapar |
| `MovieService` | `search_by_title(query)` | Film başlığında `ilike` araması yapar |
| `SeatService` | `get_by_hall(hall_id)` | Salondaki tüm koltukları getirir |
| `SeatService` | `get_vip_seats(hall_id)` | Yalnızca VIP koltukları getirir |
| `SeatService` | `get_available_seats(showtime_id, hall_id)` | Seans için dolu olmayan koltukları döndürür |
| `ShowtimeService` | `get_with_details()` | Film adı ve salon adı ile JOIN'li seans listesi |
| `TicketService` | `is_seat_taken(showtime_id, seat_id)` | Koltuğun o seans için dolu olup olmadığını kontrol eder |
| `TicketService` | `get_with_details()` | Biletleri müşteri, koltuk ve seans bilgileriyle getirir |
| `TicketService` | `get_revenue_by_movie()` | Film bazlı toplam geliri hesaplar |

---

### `ui/app.py` — `App`

Ana `CTk` penceresidir. Başlangıçta tüm sayfaları `grid`'e ekler ve `grid_remove()` ile gizler; sadece aktif sayfa görünür.

Sayfa değiştirme `_navigate(page_key)` metoduyla yapılır:
1. Önceki sayfa `grid_remove()` ile gizlenir
2. Yeni sayfa `grid()` ile gösterilir
3. Sayfanın `refresh()` metodu varsa tetiklenir

`Sidebar`'ın `on_navigate` callback'i bu metoda bağlıdır.

---

### `ui/components/sidebar.py` — `Sidebar`

240 px genişliğinde sol navigasyon paneli. `NAV_ITEMS` listesindeki ikon ve sayfa anahtarlarından butonlar üretir.

`_update_visual()` metodu yalnızca buton renklerini değiştirir, callback tetiklemez. Bu sayede `app.py`'nin `set_active()` çağrısı döngüye girmez.

`_quick_book()` metodu; Biletler sayfasına navigate ettikten 150 ms sonra `TicketsPage._on_add()`'ı çağırır ve satın alma diyaloğunu otomatik açar.

---

### `ui/components/table_widget.py` — `DataTable`

Yeniden kullanılabilir CTk tablo bileşenidir:
- Sütunlar dikey çizgiyle, satırlar yatay çizgiyle ayrılır
- Satır seçildiğinde arka plan rengi değişir ve sol kenarda kırmızı bir aksanlı çubuk belirir
- `on_select` callback'i seçili satırın dict'ini dışarıya iletir
- `load(rows)` çağrısıyla tablo tamamen yeniden render edilir

---

### `ui/components/form_dialog.py` — `FormDialog`

`CTkToplevel` tabanlı dinamik form diyaloğudur. `FormField` nesneleri listesi alarak metin girişi, textarea ve dropdown (`OptionMenu`) alanları oluşturur.

`_show_error()` metodu, her çağrıda yeni bir etiket oluşturmak yerine tek bir hata etiketini günceller. Bu sayede birden fazla validasyon hatası UI'ı bozmaz.

`on_submit` callback'i form verisini `dict` olarak alır.

---

### `ui/pages/crud_base.py` — `CRUDPage`

`MoviesPage`, `HallsPage`, `CustomersPage`, `SeatsPage`, `ShowtimesPage` ve `TicketsPage`'in miras aldığı temel sınıftır.

Otomatik oluşturduğu bileşenler: başlık, aksiyon butonları (Yeni / Düzenle / Sil / Yenile), arama çubuğu, `DataTable`, status bar.

**Thread güvenliği:** Veri çekimi daemon thread'de yapılır (`refresh → _fetch_worker → after(0, _render_rows)`); UI thread hiçbir zaman bloklanmaz.

**Cache:** Anlık arama `_cached_rows` listesi üzerinde çalışır. Her tuşa basışta Supabase'e istek gitmez; yalnızca `refresh()` çağrısında veri yenilenir.

Alt sınıfların override etmesi gereken metodlar: `_get_all`, `_to_row_dict`, `_build_add_form`, `_build_edit_form`, `_delete_record`.

---

### `ui/pages/dashboard.py` — `DashboardPage`

`ThreadPoolExecutor` ile 7 sorguyu eş zamanlı çalıştırır:
- 5 adet kayıt sayısı (film, salon, seans, bilet, müşteri)
- Son biletlerin detaylı listesi
- Film bazlı gelir özeti

Sonuçlar `after(0)` ile UI thread'ine teslim edilir. İstatistik kartları yüklenirken ⏳ gösterir. Son 10 bilet film / salon / koltuk / müşteri bilgisiyle listelenir; gelir özeti azalan sırada gösterilir.

---

### `ui/pages/simple_pages.py` — `MoviesPage` / `HallsPage` / `CustomersPage`

Üç basit CRUD sayfasını tek dosyada barındırır. Hepsi `CRUDPage`'i miras alır ve yalnızca zorunlu metodları uygular.

| Sayfa | Yönettiği Veri |
|---|---|
| `MoviesPage` | Film kataloğu: başlık, süre, vizyon tarihi, açıklama |
| `HallsPage` | Salon listesi: ad, toplam koltuk |
| `CustomersPage` | Müşteri listesi: ad, soyad, email, telefon |

---

### `ui/pages/seats_page.py` — `SeatsPage`

Koltukları salon bazında filtreler. Salon listesi `_get_all()` içinde her refresh'te Supabase'den taze çekilir; yeni salon eklendikten sonra filtre dropdown'ı otomatik güncellenir.

---

### `ui/pages/showtimes_page.py` — `ShowtimesPage`

Seansları film adı ve salon adıyla birlikte listeler (JOIN sorgusu). Form açılırken film ve salon listeleri cache'e alınır; cache doluysa tekrar Supabase'e gidilmez. Seans tarihi ISO 8601 formatında kaydedilir, tabloda `dd.mm.yyyy ss:dd` biçiminde görünür.

---

### `ui/pages/tickets_page.py` — `TicketsPage`

En karmaşık sayfadır. `CRUDPage`'in tablo kısmına ek olarak `SeatBookingDialog` adlı koltuk satın alma diyaloğunu içerir.

**Satın alma akışı:**
1. Müşteri seçilir (dropdown)
2. Seans seçilir (dropdown)
3. "Koltukları Göster" tıklanır
4. `get_by_hall()` ile salonun tüm koltukları çekilir; `get_available_seats()` ile dolu olanlar belirlenir
5. Dolu koltuklar koyu kırmızı + `disabled` buton olarak gösterilir; boş koltuklar tıklanabilir
6. Koltuk seçilip Satın Al'a basıldığında `is_seat_taken()` ile sunucu tarafı tekrar kontrol edilir (race condition koruması)
7. Bilet oluşturulur, tablo yenilenir

---

## 5. Veritabanı Mimarisi

Supabase üzerinde çalışan PostgreSQL veritabanıdır. 5 ana tablo ve 1 görünüm içerir.

### İlişki Özeti

```
customers ──────────────────────────────────────┐
                                                 │
movies ──────────┐                              │
                 ▼                              │
halls ───► showtimes ◄── seats ◄── tickets ◄───┘
  │                         ▲
  └─────────────────────────┘
```

| Tablo | PK | FK'lar |
|---|---|---|
| `customers` | `customer_id` | — |
| `movies` | `movie_id` | — |
| `halls` | `hall_id` | — |
| `seats` | `seat_id` | `hall_id → halls` |
| `showtimes` | `showtime_id` | `movie_id → movies`, `hall_id → halls` |
| `tickets` | `ticket_id` | `showtime_id → showtimes`, `seat_id → seats`, `customer_id → customers` |

---

### `customers`

| Sütun | Tip | Zorunlu | Açıklama |
|---|---|---|---|
| `customer_id` | `integer (serial)` | ✓ | Birincil anahtar, otomatik artar |
| `first_name` | `varchar` | ✓ | Müşteri adı |
| `last_name` | `varchar` | ✓ | Müşteri soyadı |
| `email` | `varchar` | ✓ | E-posta adresi |
| `phone_number` | `varchar` | — | Telefon numarası (opsiyonel) |

---

### `movies`

| Sütun | Tip | Zorunlu | Açıklama |
|---|---|---|---|
| `movie_id` | `integer (serial)` | ✓ | Birincil anahtar |
| `title` | `varchar` | ✓ | Film başlığı |
| `description` | `text` | — | Film açıklaması |
| `duration_minutes` | `integer` | ✓ | Süre (dakika) |
| `release_date` | `date` | — | Vizyon tarihi |

---

### `halls`

| Sütun | Tip | Zorunlu | Açıklama |
|---|---|---|---|
| `hall_id` | `integer (serial)` | ✓ | Birincil anahtar |
| `name` | `varchar` | ✓ | Salon adı (örn. `Salon 1 (3D)`) |
| `total_seats` | `integer` | ✓ | Toplam koltuk kapasitesi |

---

### `seats`

| Sütun | Tip | Zorunlu | Açıklama |
|---|---|---|---|
| `seat_id` | `integer (serial)` | ✓ | Birincil anahtar |
| `hall_id` | `integer` | ✓ | FK → `halls.hall_id` |
| `row_letter` | `varchar` | ✓ | Sıra harfi (A = perde önü) |
| `seat_number` | `integer` | ✓ | Koltuk numarası |
| `is_vip` | `boolean` | — | VIP koltuk işareti (varsayılan: `false`) |

---

### `showtimes`

| Sütun | Tip | Zorunlu | Açıklama |
|---|---|---|---|
| `showtime_id` | `integer (serial)` | ✓ | Birincil anahtar |
| `movie_id` | `integer` | ✓ | FK → `movies.movie_id` |
| `hall_id` | `integer` | ✓ | FK → `halls.hall_id` |
| `start_time` | `timestamp` | ✓ | Seans başlangıç tarihi ve saati |
| `price` | `numeric` | ✓ | Bilet fiyatı (₺) |

---

### `tickets`

| Sütun | Tip | Zorunlu | Açıklama |
|---|---|---|---|
| `ticket_id` | `integer (serial)` | ✓ | Birincil anahtar |
| `showtime_id` | `integer` | ✓ | FK → `showtimes.showtime_id` |
| `seat_id` | `integer` | ✓ | FK → `seats.seat_id` |
| `customer_id` | `integer` | ✓ | FK → `customers.customer_id` |
| `purchase_time` | `timestamp` | — | Satın alma zamanı (varsayılan: `CURRENT_TIMESTAMP`) |

---

### `vw_ticket_details` (VIEW)

Bilet, müşteri, seans, film, salon ve koltuk bilgilerini birleştiren PostgreSQL görünümüdür. Rapor ve listeleme sorgularını sadeleştirmek için oluşturulmuştur.

Sütunlar: `Bilet No`, `Müşteri`, `Film`, `Salon`, `Koltuk`, `Koltuk Tipi`, `Seans Vakti`, `Fiyat`, `Satın Alma Zamanı`

---

### Veri Akışı — Bilet Satışı

Bir bilet satın alındığında sırayla şu Supabase sorguları çalışır:

```
1. seats        → get_by_hall(hall_id)
                  Salonun tüm koltukları

2. tickets      → get_available_seats(showtime_id, hall_id)
                  Dolu seat_id'ler çekilir, fark hesaplanır

3. tickets      → is_seat_taken(showtime_id, seat_id)
                  Race condition koruması için son kontrol

4. tickets      → create(ticket)
                  INSERT

5. tickets JOIN → get_with_details()
   customers       Tablo yenilenir
   seats
   showtimes
   movies
   halls
```

---

## 6. Mimari Kararlar

### Katmanlı Yapı
UI katmanı hiçbir zaman doğrudan Supabase istemcisine erişmez; yalnızca servis metodlarını çağırır. Akış her zaman `UI → Service → Supabase` şeklindedir.

### Singleton Bağlantı
`config/supabase_client.py`, uygulama boyunca tek bir `Client` nesnesi kullanılmasını sağlar. Çoklu bağlantı açılmasının önüne geçer.

### Thread Güvenliği
CustomTkinter, UI güncellemelerinin ana thread'den yapılmasını gerektirir. Daemon thread'lerde yapılan tüm Supabase çağrıları sonuçlarını `after(0, callback)` ile ana thread'e iletir. Thread içinden hiçbir zaman doğrudan widget güncellenmez.

### Cache Stratejisi
`CRUDPage._cached_rows`, en son yüklenen veriyi tutar. Arama her tuşa basışta bu liste üzerinde çalışır; Supabase'e sadece `refresh()` çağrısında gidilir. Gereksiz ağ trafiği önlenir.

---

## 7. Renk Paleti

Tüm sayfalarda tutarlı olarak kullanılan koyu sinema teması:

| Değişken | Hex | Kullanım |
|---|---|---|
| `BG / PAGE_BG` | `#051424` | Sayfa arka planı |
| `CARD` | `#0D1C2D` | Kart arka planları |
| `PANEL` | `#122131` | Panel arka planları |
| `ACCENT` | `#E11D48` | Butonlar, başlık vurgusu, aktif seçim |
| `PRIMARY` | `#FFB3B6` | Başlık metinleri |
| `TXT` | `#D4E4FA` | Normal metin |
| `TXT_MUTED` | `#E5BDBE` | İkincil metin |
| `VIP_CLR` | `#533483` | VIP koltuk rengi |
| `GOLD` | `#C8A96E` | Perde göstergesi |
| `BORDER` | `#273647` | Tablo çizgileri, ayraçlar |
| `BRAND_RED` | `#E11D48` | Sidebar Quick Book butonu |

---

*Cinemay · Onur Kuday · 24640140020*