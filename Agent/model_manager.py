import sys
import gc
from llama_cpp import Llama
from colorama import Fore
import config  
import time 
import os 
from datetime import datetime 
import ctypes
from ctypes import wintypes

try:
    import torch 
except ImportError:
    torch = None

def _write_log_manager(message: str):
    log_path = config.DIR_HISTORY / "debug_log.txt"
    timestamp = datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")
    os.makedirs(config.DIR_HISTORY, exist_ok=True) 
    with open(log_path, 'a', encoding='utf-8') as f:
        f.write(f"{timestamp} [MANAGER] {message}\n")

class ModelManager:
    def __init__(self):
        self.current_role = None
        self.llm = None
        self.n_ctx = 4096
        
        # 🔥 СНИЖАЕМ СЛОИ ДО 8 (Безопасность)
        # У тебя 3050 (4GB). 12 слоев DeepSeek Q6 занимают ~1.8 ГБ.
        # В момент смены моделей VRAM тоже фрагментируется.
        # 8 слоев — это 100% стабильность. Пусть лучше чуть медленнее, но без вылетов.
        self.gpu_layers = 4

    def _nuclear_cleanup(self):
        """ПРИНУДИТЕЛЬНЫЙ СБРОС RAM В ФАЙЛ ПОДКАЧКИ"""
        print(Fore.BLACK + "🧹 [МЕНЕДЖЕР] Жесткая очистка памяти...")
        
        # 1. Удаляем объект
        if self.llm:
            del self.llm
            self.llm = None
        
        # 2. Чистим Python
        gc.collect()
        
        # 3. Чистим CUDA (Видеокарту)
        if torch and torch.cuda.is_available():
            torch.cuda.empty_cache()

        # 4. 🔥 WINDOWS API: ВЫКИНУТЬ ВСЁ В SWAP 🔥
        try:
            # Получаем дескриптор текущего процесса
            pid = os.getpid()
            handle = ctypes.windll.kernel32.OpenProcess(0x1F0FFF, False, pid)
            # Приказываем Windows очистить рабочий набор памяти
            ctypes.windll.psapi.EmptyWorkingSet(handle)
            ctypes.windll.kernel32.CloseHandle(handle)
            print(Fore.BLACK + "📉 RAM сброшена в Swap.")
        except Exception as e:
            print(Fore.RED + f"⚠️ Ошибка API очистки: {e}")

        # Даем системе время "остыть"
        time.sleep(3)

    def get_model(self, role="THINKER"):
        if role == "THINKER": target_path = str(config.MODEL_THINKER_PATH)
        elif role == "CODER": target_path = str(config.MODEL_CODER_PATH)
        else: target_path = str(config.MODEL_RESEARCHER_PATH)

        # Если роль та же — не трогаем
        if self.current_role == role and self.llm:
            return self.llm

        print(Fore.CYAN + f"\n🔄 [SYSTEM] Смена: {self.current_role} -> {role}")
        _write_log_manager(f"Swap to {role}")

        # ЗАПУСК ЯДЕРНОЙ ОЧИСТКИ
        self._nuclear_cleanup()

        # ПОПЫТКИ ЗАГРУЗКИ
        attempts = 3
        for i in range(attempts):
            try:
                print(Fore.YELLOW + f"⚡ Загрузка {role} (Попытка {i+1})...")
                
                self.llm = Llama(
                    model_path=target_path,
                    n_ctx=self.n_ctx,
                    n_gpu_layers=self.gpu_layers, # Теперь 8 слоев
                    verbose=False
                )
                
                self.current_role = role
                print(Fore.GREEN + f"✅ УСПЕХ: {role} готова (VRAM: {self.gpu_layers} layers).")
                return self.llm

            except Exception as e:
                print(Fore.RED + f"⚠️ Сбой (RAM 100%?): {e}")
                
                # Если сбой — значит память забита. Ждем и чистим снова.
                print(Fore.BLACK + "⏳ Жду 15 секунд для Swap-out...")
                self._nuclear_cleanup()
                time.sleep(15) # Долгая пауза
        
        print(Fore.RED + "❌ КРИТИЧЕСКАЯ ОШИБКА ПАМЯТИ.")
        sys.exit(1)