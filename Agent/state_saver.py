import json
import os
from pathlib import Path
from colorama import Fore

STATE_FILE_NAME = "agent_state_safe.json"

def save_full_state(agi, history_dir):
    """
    Сохраняет состояние в JSON (безопасно и читаемо).
    """
    save_path = Path(history_dir) / STATE_FILE_NAME
    
    # Собираем данные
    state_data = {
        'cycle_count': agi.cycle_count,
        'short_term_memory': getattr(agi, 'short_term_memory', ""),
        # 🔥 FIX: Сохраняем сжатую историю (иначе агент забудет всё после перезапуска)
        'conversation_summary': getattr(agi, 'conversation_summary', ""),
        'recent_history': getattr(agi, 'recent_history', [])[-2:], # Оставляем хвостик истории
        
        'goals': agi.planner.goals,
        'evolution_weights': getattr(agi, 'evo_opt', {}).get_params().get('weights', [0.5, 0.5, 0.5]) if hasattr(agi, 'evo_opt') else [0.5, 0.5, 0.5]
    }
    
    try:
        os.makedirs(save_path.parent, exist_ok=True)
        with open(save_path, 'w', encoding='utf-8') as f: 
            json.dump(state_data, f, indent=4, ensure_ascii=False)
    except Exception as e: 
        print(Fore.RED + f"❌ ОШИБКА СОХРАНЕНИЯ JSON: {e}")

def load_full_state(agi, history_dir):
    """
    Восстанавливает данные из JSON.
    """
    load_path = Path(history_dir) / STATE_FILE_NAME
    
    if load_path.exists():
        try:
            with open(load_path, 'r', encoding='utf-8') as f:
                state_data = json.load(f)
            
            agi.cycle_count = state_data.get('cycle_count', 0)
            agi.short_term_memory = state_data.get('short_term_memory', "")
            # 🔥 FIX: Восстанавливаем сжатую историю
            agi.conversation_summary = state_data.get('conversation_summary', "")
            agi.recent_history = state_data.get('recent_history', [])
            
            if hasattr(agi, 'planner'):
                agi.planner.goals = state_data.get('goals', [])
                
            print(Fore.GREEN + f"📂 Загружено сохранение (Цикл {agi.cycle_count}).")
            return state_data.get('evolution_weights', [0.5, 0.5, 0.5])

        except Exception as e: 
            print(Fore.RED + f"⚠️ Ошибка загрузки сохранения: {e}")
            return [0.5, 0.5, 0.5]
    else:
        print(Fore.YELLOW + "📂 Сохранений нет, начинаем новую жизнь.")
        return [0.5, 0.5, 0.5]