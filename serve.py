"""
Basit HTTP sunucusu - Web arayüzünü localhost'ta servis etmek için
"""

import http.server
import socketserver
import webbrowser
import os

PORT = 8081  # 8080 yerine 8081 kullan
DIRECTORY = "."

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)
    
    def end_headers(self):
        # CORS headers ekle
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

def main():
    os.chdir(DIRECTORY)
    
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print(f"🌐 HTTP sunucusu http://localhost:{PORT} adresinde çalışıyor")
        print(f"📁 Dizin: {os.path.abspath(DIRECTORY)}")
        print(f"🔗 Web arayüzü: http://localhost:{PORT}/index.html")
        print("\nAPI sunucusunu ayrı bir terminalde başlatın:")
        print("  python app.py")
        print("\nTarayıcıyı otomatik açmak için 'a' tuşuna basın...")
        
        # Kullanıcı girişi bekleyelim
        user_input = input("Tarayıcıyı açmak istiyor musunuz? (e/h): ")
        if user_input.lower() == 'e' or user_input.lower() == 'a':
            webbrowser.open(f"http://localhost:{PORT}/index.html")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n👋 Sunucu kapatılıyor...")
            httpd.shutdown()

if __name__ == "__main__":
    main()