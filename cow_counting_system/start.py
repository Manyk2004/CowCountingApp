#!/usr/bin/env python3
"""
Запуск веб-приложения для мониторинга коров
"""

import uvicorn
import webbrowser
from pathlib import Path

def main():
    # Проверяем наличие необходимых директорий
    Path("uploads").mkdir(exist_ok=True)
    Path("results").mkdir(exist_ok=True)
    Path("reports").mkdir(exist_ok=True)
    Path("templates").mkdir(exist_ok=True)   
    
    print("=" * 60)
    print("🚀 Запуск системы мониторинга коров")
    print("=" * 60)
    print("Сервер будет запущен по адресу: http://localhost:8000")
    print("\nДля остановки сервера нажмите Ctrl+C")
    print("=" * 60)
    
    # Автоматическое открытие браузера
    try:
        webbrowser.open("http://localhost:8000")
    except:
        pass
    
    # Запуск сервера
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)

if __name__ == "__main__":
    main()