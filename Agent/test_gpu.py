import os
from llama_cpp import Llama
import config

# Путь к модели
model_path = str(config.MODEL_THINKER_PATH)

print(f"📂 Проверка пути: {model_path}")
print(f"⚖️ Размер файла: {os.path.getsize(model_path) / (1024*1024):.2f} MB")

try:
    print("⏳ Попытка загрузки (VERBOSE=TRUE)...")
    # Включаем verbose=True, чтобы видеть логи CUDA
    llm = Llama(
        model_path=model_path,
        n_ctx=2048,          # Минимум контекста
        n_gpu_layers=10,     # Твой тест
        verbose=True         # ГЛАВНОЕ: покажет почему падает
    )
    print("✅ УСПЕХ! Модель загрузилась.")
except Exception as e:
    print(f"\n❌ ОШИБКА: {e}")