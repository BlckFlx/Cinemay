"""
Gelişmiş Supabase debug — tablo listesi, schema kontrolü, RLS testi.
Çalıştırmak için: py debug_advanced.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

from config.supabase_client import get_client

client = get_client()

print("=" * 60)
print("GELİŞMİŞ SUPABASE DEBUG")
print("=" * 60)

# ── 1. Bağlanılan proje bilgisi ──────────────────────────────────────────────
url = os.getenv("SUPABASE_URL", "")
key = os.getenv("SUPABASE_KEY", "") or os.getenv("SUPABASE_ANON_KEY", "")
print(f"\n🔗 SUPABASE_URL: {url}")
print(f"🔑 KEY prefix:    {key[:20]}...")
print(f"🔑 KEY length:    {len(key)}")
if "service_role" in key:
    print("   ⚠️  Bu SERVICE ROLE key (RLS bypass eder)")
elif "anon" in key:
    print("   ℹ️  Bu ANON key (RLS politikalarına tabi)")

# ── 2. Tablo listesini çek (pg_catalog üzerinden) ────────────────────────────
print("\n📋 Supabase'deki tablolar (public schema):")
try:
    resp = client.rpc("get_tables").execute()
    print(f"   RPC sonucu: {resp.data}")
except Exception as e:
    print(f"   RPC yok, alternatif deneniyor...")
    try:
        # Doğrudan pg_tables sorgusu
        resp = client.table("pg_tables").select("tablename").eq("schemaname", "public").execute()
        tables = [r["tablename"] for r in resp.data if not r["tablename"].startswith("pg_") and not r["tablename"].startswith("_")]
        for t in tables:
            print(f"   • {t}")
    except Exception as e2:
        print(f"   ❌ Tablo listesi alınamadı: {e2}")

# ── 3. Her tablo için detaylı test ──────────────────────────────────────────
TEST_TABLES = ["movies", "halls", "seats", "showtimes", "customers", "tickets"]

print("\n" + "-" * 60)
print("DETAYLI TABLO TESTLERİ")
print("-" * 60)

for table in TEST_TABLES:
    print(f"\n📦 {table}")
    
    # 3a. select * (anon key ile)
    try:
        resp = client.table(table).select("*").execute()
        data = resp.data
        print(f"   select('*')     → {len(data)} kayıt")
        if data:
            print(f"   İlk kayıt ID:   {data[0].get(list(data[0].keys())[0])}")
    except Exception as e:
        print(f"   select('*')     → ❌ HATA: {e}")
    
    # 3b. Sadece ID sütunu
    try:
        pk_map = {"movies":"movie_id","halls":"hall_id","seats":"seat_id",
                  "showtimes":"showtime_id","customers":"customer_id","tickets":"ticket_id"}
        pk = pk_map.get(table, "id")
        resp = client.table(table).select(pk).execute()
        print(f"   select('{pk}')   → {len(resp.data)} kayıt")
    except Exception as e:
        print(f"   select('{pk}')   → ❌ HATA: {e}")

# ── 4. RLS durumu tahmini ────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("TEŞHİS")
print("=" * 60)
print("""
Eğer yukarıda select('*') → 0 kayıt ama Supabase Dashboard'da veri varsa:

  ➤ SEBEP 1: FARKLI PROJE
    .env'deki SUPABASE_URL, Dashboard'da açık olan projeden farklı.
    Kontrol: URL'ler eşleşiyor mu?

  ➤ SEBEP 2: RLS (Row Level Security) — EN MUHTEMEL
    Tablolarda RLS aktif ve anon key için SELECT politikası YOK.
    Çözüm: Dashboard → Table Editor → tablo → Policies → 
           "Enable RLS" varsa, "New Policy" → "SELECT for anon" ekle

  ➤ SEBEP 3: FARKLI SCHEMA
    Veriler 'public' dışında bir schema'da (örn: 'auth', 'storage').
    Çözüm: Tablo isimlerinin public.movies şeklinde olduğundan emin ol.

  ➤ SEBEP 4: FARKLI TABLO İSİMLERİ
    Dashboard'daki tablo isimleri koddakilerden farklı.
    Örn: "movie" yerine "movies", "film" vs.
""")

print("=" * 60)
print("LÜTFEN BANA ŞUNU SÖYLE:")
print("=" * 60)
print("1. Supabase Dashboard'daki proje URL'si nedir?")
print("2. .env'deki SUPABASE_URL ile eşleşiyor mu?")
print("3. Dashboard → Table Editor'da tablo isimleri:")
print("   movies, halls, seats, showtimes, customers, tickets mi?")
print("4. Herhangi bir tabloya tıklayınca sağ üstte 'RLS enabled' yazıyor mu?")
print("=" * 60)
