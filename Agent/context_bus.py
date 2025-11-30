import json
import ast
from dataclasses import dataclass, field
from typing import List

@dataclass
class StrictPacket:
    task_id: str
    objective: str
    theory: str = ""
    steps: List[str] = field(default_factory=list)
    
    # --- НОВОЕ: Выбор инструмента ---
    tool_name: str = ""   # "SEARCH", "WEB", "NONE"
    tool_query: str = ""  # "Архитектура AGI на Python"
    
    target_filepath: str = ""
    risk_score: float = 0.0

class QualityControl:
    @staticmethod
    def verify_theory(packet: StrictPacket) -> tuple[bool, str]:
        # Теперь теория валидна, если мы либо пишем код, либо ищем информацию
        if not packet.target_filepath and not packet.tool_name:
             return False, "Агент ничего не выбрал: ни кода, ни поиска."
        if len(packet.theory) < 20: 
             return False, "Теория слишком короткая."
        return True, "OK"

    @staticmethod
    def verify_syntax(code: str) -> tuple[bool, str]:
        if not code.strip(): return False, "Код пуст."
        try:
            ast.parse(code)
            return True, "OK"
        except SyntaxError as e: return False, f"Ошибка синтаксиса: {e}"