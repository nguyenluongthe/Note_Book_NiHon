#!/usr/bin/env python3
"""
Japanese Vocabulary Notebook (Sổ tay từ vựng tiếng Nhật)
Startup script: Launches Flask web server and automatically opens browser.
"""

import sys
import webbrowser
import threading
import time
import config
from app import create_app

def open_browser(url: str):
    time.sleep(1.2)
    print(f"🌐 Đang mở trình duyệt: {url}")
    webbrowser.open(url)

def main():
    print("=" * 60)
    print("🌸 SỔ TAY TỪ VỰNG TIẾNG NHẬT (JAPANESE VOCABULARY NOTEBOOK)")
    print("=" * 60)
    print(f"📦 Backend: Python {sys.version.split()[0]} + Flask")
    print(f"📁 Cơ sở dữ liệu: {config.DB_PATH}")
    print(f"⚡ Trực quan & Nhẹ: HTML5, CSS3, ES6 (Zero npm dependencies)")
    print(f"🚀 Địa chỉ truy cập: http://{config.HOST}:{config.PORT}")
    print("=" * 60)
    print("Nhấn Ctrl + C để dừng ứng dụng.\n")

    app = create_app()

    # Launch browser in a background thread
    server_url = f"http://{config.HOST}:{config.PORT}"
    threading.Thread(target=open_browser, args=(server_url,), daemon=True).start()

    app.run(host=config.HOST, port=config.PORT, debug=False)

if __name__ == "__main__":
    main()
