"""
Supabase debug scripti — hangi tablodan ne döndüğünü gösterir.
Çalıştırmak için: python debug_supabase.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

from config.supabase_client import get_client

client = get_client()

TABLES = ["movies", "halls", "seats", "showtimes", "customers", "tickets"]

print("=" * 60)
print("SUPABASE DEBUG")
print("=" * 60)

for table in TABLES:
    print(f"\n📦 Tablo: {table}")
    try:
        # 1. Ham sorgu — count ile
        resp = client.table(table).select("*", count="exact").limit(5).execute()
        count = getattr(resp, "count", "?")
        data = getattr(resp, "data", [])
        print(f"   ✅ Bağlantı OK | count={count} | data_len={len(data)}")
        if data:
            print(f"   📋 İlk kayıt: {data[0]}")
        else:
            print(f"   ⚠️  data BOŞ (veri yok veya erişim engelli)")
    except Exception as e:
        print(f"   ❌ HATA: {e}")

print("\n" + "=" * 60)
print("RLS (Row Level Security) muhtemel nedeni:")
print("   Eğer count>0 ama data=[] → RLS politikası veriyi gizliyor")
print("   Eğer count=0 ve data=[] → Tablo gerçekten boş")
print("=" * 60)
