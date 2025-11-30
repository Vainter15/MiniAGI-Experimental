import subprocess
import sys
import os
import config
from colorama import Fore

class CodeExecutor:
    """
    Инструмент для безопасного запуска кода из Песочницы.
    """
    
    def execute_file(self, filename):
        target_path = config.DIR_SANDBOX / filename
        
        if not target_path.exists():
            return f"❌ Ошибка: Файл {filename} не найден в Sandbox. Сначала создай его (CODE)."

        # 🔥 ПРОВЕРКА НА input()
        try:
            with open(target_path, 'r', encoding='utf-8') as f:
                code_content = f.read()
            if "input(" in code_content:
                return "❌ ОШИБКА: Использование input() ЗАПРЕЩЕНО. Используй жестко заданные переменные."
        except Exception as e:
            return f"❌ Ошибка проверки файла: {e}"

        print(Fore.YELLOW + f"⚙️ [EXEC] Запуск {filename}...")

        try:
            # Запуск с таймаутом 15 сек
            result = subprocess.run(
                [sys.executable, str(target_path)],
                capture_output=True,
                text=True,
                timeout=15,
                cwd=config.DIR_SANDBOX 
            )
            
            output = result.stdout
            errors = result.stderr
            
            report = ""
            if output: report += f"--- STDOUT ---\n{output[:2000]}\n"
            if errors: report += f"--- STDERR ---\n{errors[:2000]}\n"
                
            if result.returncode == 0:
                if not report.strip(): return "✅ Скрипт выполнен, но вывод пуст."
                return f"✅ УСПЕХ:\n{report}"
            else:
                return f"❌ ОШИБКА ВЫПОЛНЕНИЯ (Code {result.returncode}):\n{report}"

        except subprocess.TimeoutExpired:
            return "❌ ОШИБКА: Скрипт работал слишком долго (Timeout 15s) и был убит."
        except Exception as e:
            return f"❌ Системная ошибка запуска: {e}"