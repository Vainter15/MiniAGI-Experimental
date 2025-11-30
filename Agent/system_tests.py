# Sandbox/system_tests.py

import sys
import os
from pathlib import Path
from colorama import Fore
import config

def run_system_health_checks():
    """
    Выполняет критические проверки при запуске MiniAGI:
    1. Проверка существования ключевых папок.
    2. Тест доступности LLM-моделей.
    """
    
    # 1. Проверка основных папок
    print(Fore.BLACK + "--- [SYSTEM CHECK] Проверка путей ---")
    critical_dirs = {
        "SANDBOX": config.DIR_SANDBOX, 
        "HISTORY": config.DIR_HISTORY, 
        "RESEARCH": config.DIR_RESEARCH
    }
    
    for name, path in critical_dirs.items():
        if not path.exists():
            print(Fore.RED + f"❌ КРИТИЧЕСКАЯ ОШИБКА: Не найдена папка {name}: {path}")
            sys.exit(1)
        print(Fore.BLACK + f"✅ Папка {name} OK.")

    # 2. Проверка доступности файлов моделей (самая частая причина сбоя)
    print(Fore.BLACK + "--- [SYSTEM CHECK] Проверка файлов LLM ---")
    model_paths = {
        "THINKER": config.MODEL_THINKER_PATH,
        "CODER": config.MODEL_CODER_PATH,
        "RESEARCHER": config.MODEL_RESEARCHER_PATH
    }

    for role, path in model_paths.items():
        if not path.exists():
            print(Fore.RED + f"❌ КРИТИЧЕСКАЯ ОШИБКА: Файл модели {role} не найден: {path}")
            print(Fore.RED + "   Проверьте переменную в файле .env.")
            sys.exit(1)
            
        try:
            size_mb = os.path.getsize(path) / (1024 * 1024)
            print(Fore.BLACK + f"✅ Файл модели {role} OK. Размер: {size_mb:.2f} MB")
        except Exception as e:
            print(Fore.RED + f"❌ Ошибка доступа к файлу {role}: {e}")
            sys.exit(1)
            
    print(Fore.GREEN + "🔥 СИСТЕМА ПРОШЛА БАЗОВЫЕ ПРОВЕРКИ. 🔥")
    print(Fore.BLACK + "---------------------------------------")
    return True

if __name__ == "__main__":
    # Запуск теста напрямую
    run_system_health_checks()