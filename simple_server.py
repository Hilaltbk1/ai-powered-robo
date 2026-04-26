"""
Çok basit HTTP sunucusu - Sadece dosya servis etmek için
"""

import http.server
import socketserver
import webbrowser
import threading
import time

PORT = 8082  # Farklı bir port

def start_server():
    """HTTP sunucusunu başlat"""
    handler = http.server.SimpleHTTPRequestHandler
    
    with socketserver.TCPServer(("", PORT), handler) as httpd:
        print(f"✅ HTTP sunucusu başlatıldı: http://localhost:{PORT}")
        print(f"🌐 Web arayüzü: http://localhost:{PORT}/index.html")
        print("📁 Dizin: mevcut klasör")
        print("\n⏳ Sunucu çalışıyor... (Ctrl+C ile durdur)")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n👋 Sunucu durduruluyor...")

def main():
    """Ana fonksiyon"""
    print("Bireysel Yatırım Tercihi Karar Destek Sistemi")
    print("=" * 50)
    
    # API kontrolü
    print("1. API sunucusu kontrol ediliyor...")
    try:
        import requests
        response = requests.get("http://localhost:8000/", timeout=2)
        if response.status_code == 200:
            print("   ✅ API sunucusu çalışıyor: http://localhost:8000")
        else:
            print("   ⚠️ API sunucusu yanıt vermiyor")
    except:
        print("   ❌ API sunucusu çalışmıyor!")
        print("   Lütfen önce başka bir terminalde çalıştırın:")
        print("   python app.py")
        return
    
    # Tarayıcıyı aç
    print("\n2. Tarayıcı açılıyor...")
    url = f"http://localhost:{PORT}/index.html"
    webbrowser.open(url)
    print(f"   ✅ Tarayıcıda açıldı: {url}")
    
    # HTTP sunucusunu başlat
    print("\n3. HTTP sunucusu başlatılıyor...")
    start_server()

if __name__ == "__main__":
    main()