import os
import json
from datetime import datetime
import config 
from colorama import Fore, Style 

class GoalPlanner:
    def __init__(self):
        self.goals = []
        self.journal_path = config.DIR_RESEARCH / "current_plan.json"
        self.load_state()

    def set_goal(self, text: str):
        # Проверяем, является ли цель главной миссией AGI
        is_agi_mission = "AGI" in text.upper() or "САМОУЛУЧШЕНИЕ" in text.upper()
        
        # Для AGI-миссии ставим одну начальную подцель, которую будем циклически обновлять
        if is_agi_mission:
            initial_subgoals = [{"text": "Продолжить итеративное самоулучшение (Шаг 1)", "done": False}]
        else:
            # Для обычных целей оставляем старую структуру
            initial_subgoals = [{"text": "Анализ задачи", "done": False}, {"text": "Выполнение", "done": False}]

        new_goal = {
            "id": len(self.goals) + 1,
            "goal": text,
            "status": "active",
            "created": datetime.now().isoformat(),
            "subgoals": initial_subgoals,
            "is_continuous": is_agi_mission 
        }
        self.goals.append(new_goal)
        self.save_state()
        return new_goal

    def mark_subgoal_done(self, goal_id: int):
        goal = next((g for g in self.goals if g["id"] == goal_id and g["status"] == "active"), None)
        if goal:
            # 1. Помечаем одну подцель как выполненную
            for sg in goal["subgoals"]:
                if not sg["done"]:
                    sg["done"] = True
                    print(Fore.GREEN + f"✅ Подцель завершена: {sg['text']}")
                    break
            
            # 2. Проверка завершения цели
            if all(sg["done"] for sg in goal["subgoals"]):
                
                # 🔥 КРИТИЧЕСКИЙ FIX: Если цель непрерывная (AGI-миссия)
                if goal.get("is_continuous", False):
                    # НЕ завершаем цель, а добавляем новый итеративный шаг
                    new_subgoal_text = f"Продолжить итеративное самоулучшение (Шаг {len(goal['subgoals']) + 1})"
                    goal["subgoals"].append({"text": new_subgoal_text, "done": False})
                    # Обновляем название миссии для Архитектора
                    goal["goal"] = f"Разработать архитектуру AGI. Текущий фокус: {new_subgoal_text}"
                    print(Fore.MAGENTA + f"\n🔄 АВТОНОМНОЕ ПЛАНИРОВАНИЕ: Агент перешел к {new_subgoal_text}. Цикл продолжится.")

                else:
                    # Для обычных, конечных целей - завершаем
                    goal["status"] = "completed"
                    print(Fore.YELLOW + f"\n🎉 ЦЕЛЬ ID {goal_id} ЗАВЕРШЕНА: {goal['goal'][:40]}... (Переход к следующей миссии, если есть)")

            self.save_state()

    def get_active_goals(self):
        return [g for g in self.goals if g["status"] == "active"]

    def load_state(self):
        if self.journal_path.exists():
            try:
                with open(self.journal_path, 'r', encoding='utf-8') as f:
                    self.goals = json.load(f).get("goals", [])
            except: pass

    def save_state(self):
        if not self.journal_path.parent.exists():
            self.journal_path.parent.mkdir(parents=True, exist_ok=True)
            
        with open(self.journal_path, 'w', encoding='utf-8') as f:
            json.dump({"goals": self.goals}, f, indent=4, ensure_ascii=False)