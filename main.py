"""
Cinemay - Sinema Yönetim Sistemi
=====================================
Başlatmak için:
    1. pip install -r requirements.txt
    2. .env.example dosyasını .env olarak kopyalayın
    3. SUPABASE_URL ve SUPABASE_KEY değerlerini girin
    4. python main.py
"""

import sys
import os

# Proje kökünü sys.path'e ekle (modül importları için)
sys.path.insert(0, os.path.dirname(__file__))

from ui.app import App


def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()