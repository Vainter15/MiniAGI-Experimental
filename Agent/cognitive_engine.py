import json
import os
import config

# Оставляем совместимость
try:
    from agI_algorithm import godel_machines_algorithm
except ImportError:
    def godel_machines_algorithm(data): return "PROCEED"

class AdvancedCognition:
    """
    Мозг без навязанных инструкций. 
    Чистая логика: Цель -> Инструменты -> Решение.
    """

    @staticmethod
    def _scan_agent_codebase():
        """Просто дает список файлов, чтобы агент знал границы своего тела."""
        agent_dir = config.PROJECT_ROOT / "Agent"
        if not agent_dir.exists(): return "Нет доступа к файлам."
        files = sorted([f for f in os.listdir(agent_dir) if f.endswith(".py")])
        return ", ".join(files)

    @staticmethod
    def tree_of_thought_prompt(objective, context):
        """
        ЧИСТЫЙ ПРОМПТ.
        Никаких примеров. Никаких навязанных путей.
        Только факты и инструменты.
        """
        files = AdvancedCognition._scan_agent_codebase()

        return f"""
        === 🎯 ТЕКУЩАЯ ОПЕРАТИВНАЯ ЦЕЛЬ ===
        {objective}

        === 📂 АРХИТЕКТУРА И ПАМЯТЬ ===
        Файлы проекта: [{files}]
        Контекст из памяти: 
        {context}

        === 🛠 ДОСТУПНЫЕ ИНСТРУМЕНТЫ ===
        Ты волен использовать их в любом порядке, который приведет к цели:
        
        1. ANALYZE_STRUCT — Сканирование связей между файлами.
        2. FILE — Чтение содержимого файла.
        3. CODE_MANAGER — Создание или перезапись файла.
        4. EXECUTE — Запуск Python-скрипта.
        5. SEARCH — Поиск в Google.
        6. WEB — Чтение веб-страниц.
        7. CREATIVE — Генерация идей (если зашел в тупик).
        8. BACKUP — Создание резервной копии.

        === АЛГОРИТМ РЕШЕНИЯ ===
        1. Проанализируй цель и память.
        2. Реши, какое **одно конкретное действие** продвинет тебя вперед.
        3. Не выдумывай факты. Если чего-то не знаешь — используй инструменты, чтобы узнать.

        Верни ответ СТРОГО в формате JSON:
        ```json
        {{
            "theory": "Твои мысли: почему ты выбираешь именно это действие.",
            "tool_name": "ИМЯ_ИНСТРУМЕНТА",
            "target_filepath": "имя_файла (если нужно)", 
            "tool_query": "текст запроса или код (если нужно)",
            "risk_score": 0.5
        }}
        ```
        """

    @staticmethod
    def neurosymbolic_validate(packet):
        """
        Валидация отключена.
        Мы доверяем выбору модели. Блокируем только технические сбои.
        """
        if not packet.tool_name or packet.tool_name == "NONE":
            return False, "Инструмент не выбран."
            
        return True, "OK"