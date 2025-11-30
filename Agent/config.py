import os
from pathlib import Path
from dotenv import load_dotenv
import sys
# 🔥 Важно: здесь НЕТ импорта из Agent или sys.path.append

# =============================================================================
# 🔧 ЦЕНТРАЛЬНАЯ КОНФИГУРАЦИЯ ПУТЕЙ
# =============================================================================

# 1. Вычисляем корень проекта
BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent

# 2. Загружаем .env
env_path = PROJECT_ROOT / ".env"
load_dotenv(env_path)

# 🔥 ФУНКЦИЯ ДЛЯ ЧТЕНИЯ ПУТЕЙ (Не вызывает конфликтов)
def _clean_and_resolve_path(env_var_name: str) -> Path:
    """Читает переменную окружения, удаляет кавычки/слэши и возвращает Path."""
    path_str = os.getenv(env_var_name, "")
    
    # 1. СТРОГАЯ ОЧИСТКА
    cleaned_path = path_str.strip('"').strip("'").strip()
    
    if not cleaned_path:
        # Критическая ошибка, если переменная отсутствует
        print(f"\nCRITICAL ERROR: Variable {env_var_name} in .env is empty or missing!", file=sys.stderr)
        sys.exit(1)

    # 2. Pathlib
    p = Path(cleaned_path)
    
    # 3. Возвращаем абсолютный путь
    return p

# 3. Пути к системным папкам (ОПРЕДЕЛЯЮТСЯ ЗДЕСЬ)
DIR_APP       = PROJECT_ROOT / "APP"
DIR_SANDBOX   = PROJECT_ROOT / "Sandbox"
DIR_HISTORY   = PROJECT_ROOT / "Histori"
DIR_RESEARCH  = PROJECT_ROOT / "Research"

# 4. Пути к LLM моделям
MODEL_THINKER_PATH    = _clean_and_resolve_path("MODEL_PATH_THINKER")
MODEL_CODER_PATH      = _clean_and_resolve_path("MODEL_PATH_CODER")
MODEL_RESEARCHER_PATH = _clean_and_resolve_path("MODEL_PATH_RESEARCHER")

# 5. Ключи для Google Search
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
GOOGLE_CX = os.getenv("GOOGLE_CX", "")

# 6. Настройки среды
EVOLUTION_MODE = os.getenv("EVOLUTION_MODE", "FALSE").upper() == "TRUE"