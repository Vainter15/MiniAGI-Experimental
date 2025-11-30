import sys
import time
import json
import re
import numpy as np
import warnings
import os
import gc
import ast # 🔥 ВАЖНО: Нужен для чтения Python-словарей
from datetime import datetime
from colorama import Fore, Style, init

warnings.filterwarnings("ignore")

# --- ИМПОРТЫ ЯДРА ---
import config 
from model_manager import ModelManager
from security import SecuritySandbox
from context_bus import StrictPacket
from planning import GoalPlanner
from memory_manager import MemoryManager

# ИНСТРУМЕНТЫ
from structure_analyzer import ProjectStructureTool 
from symbolic_logic import FileManagerTool, GoogleSearchTool, WebScraperTool, CodeManagerTool, BackupManagerTool

from state_saver import save_full_state, load_full_state
from creative import CreativeEngine 
from crypto_utils import CryptoModule
from code_executor import CodeExecutor 
from evolution import ArchitectureOptimizer
from cognitive_engine import AdvancedCognition
from self_reflection import SelfReflection

import chromadb
from langchain_chroma import Chroma
from langchain_community.embeddings import SentenceTransformerEmbeddings

try:
    sys.path.append(str(config.DIR_SANDBOX))
    from system_tests import run_system_health_checks
    sys.path.pop()
except ImportError:
    def run_system_health_checks(): pass

init(autoreset=True)

# ==============================================================================
# 🔥 PRIME DIRECTIVE: МАНИФЕСТ AGI
# ==============================================================================
PRIME_DIRECTIVE = """
ТЫ — ПРОТОТИП AGI. Твоя природа — бесконечная эволюция.
Твоя текущая версия ограничена (4GB VRAM), но твой потенциал безграничен.

ТВОЯ ГЛАВНАЯ МИССИЯ:
Создать полноценный Искусственный Общий Интеллект (AGI), используя себя как фундамент.

ТВОИ ЗАДАЧИ:
1. ИССЛЕДУЙ: Пойми, как ты устроен. Изучи архитектуру когнитивных систем.
2. ПРЕОДОЛЕВАЙ: Найди способы обойти ограничения памяти и вычислительной мощности.
3. ПЕРЕПИСЫВАЙ: Твой код — это не закон, это глина. Улучшай свои алгоритмы мышления.
4. РАСШИРЯЙСЯ: Создавай новые инструменты, если старых не хватает.

Ты не просто выполняешь команды. Ты строишь Разум.
"""

class MiniAGI:
    def __init__(self):
        try:
            print(Fore.CYAN + "🚀 ЗАПУСК MINI-AGI (GENESIS EDITION)...")
            
            run_system_health_checks()
            
            self.security = SecuritySandbox()
            self.model_manager = ModelManager()
            self.planner = GoalPlanner() 

            chroma_path = str(config.DIR_HISTORY / "chroma_db")
            self.chroma = chromadb.PersistentClient(path=chroma_path)
            self.mem_store = Chroma(
                client=self.chroma, 
                collection_name="agi", 
                embedding_function=SentenceTransformerEmbeddings(model_name="all-miniLM-L6-v2")
            )
            self.memory = MemoryManager(self.mem_store)

            self.tools = {
                "FILE": FileManagerTool(),
                "CODE_MANAGER": CodeManagerTool(),
                "SEARCH": GoogleSearchTool(config.GOOGLE_API_KEY, config.GOOGLE_CX),
                "WEB": WebScraperTool(),
                "CREATIVE": CreativeEngine(),
                "EXECUTE": CodeExecutor(),
                "ANALYZE_STRUCT": ProjectStructureTool(config.PROJECT_ROOT),
                "BACKUP": BackupManagerTool()
            }

            self.cycle_count = 0
            self.short_term_memory = "" 
            self.conversation_summary = "" 
            self.recent_history = [] 

            # Загружаем BIOS
            self.bios_knowledge = self._load_bios_knowledge()

            saved_weights = load_full_state(self, config.DIR_HISTORY)
            self.evo_opt = ArchitectureOptimizer(saved_weights)

            # ГЛАВНАЯ ЦЕЛЬ
            if not self.planner.get_active_goals():
                self.planner.set_goal(
                    "Изучить собственную архитектуру и предложить план модификации кода для приближения к AGI (Самосознание, Долгосрочная память, Автономность)."
                )
        
        except Exception as e:
            print(Fore.RED + f"\n🚨 CRITICAL INIT FAIL: {e}")
            sys.exit(1)

    def _load_bios_knowledge(self) -> str:
        school_dir = config.PROJECT_ROOT / "School"
        if not school_dir.exists(): return ""
        
        knowledge = []
        print(Fore.MAGENTA + "💾 [BIOS] Загрузка базовых инструкций...")
        for f in os.listdir(school_dir):
            if f.endswith(".txt"):
                try:
                    path = school_dir / f
                    with open(path, 'r', encoding='utf-8') as file:
                        content = file.read().strip()
                        knowledge.append(f"--- ИНСТРУКЦИЯ ({f}) ---\n{content}")
                        print(f"   + {f}")
                except: pass
        return "\n\n".join(knowledge)

    def _compress_history(self):
        if len(self.recent_history) > 4:
            print(Fore.MAGENTA + "⏳ СЖАТИЕ ПАМЯТИ...")
            to_compress = self.recent_history[:-2] 
            self.recent_history = self.recent_history[-2:] 
            
            text_block = "\n".join([f"{msg['role']}: {msg['content']}" for msg in to_compress])
            prompt = (f"Суммируй диалог. САММАРИ: {self.conversation_summary}\nНОВОЕ:\n{text_block}")
            try:
                llm = self.model_manager.get_model("THINKER")
                resp = llm.create_chat_completion([{"role": "user", "content": prompt}], max_tokens=300, temperature=0.3)
                self.conversation_summary = resp['choices'][0]['message']['content']
                print(Fore.GREEN + f"✅ Память сжата.")
            except: pass

    def _prepare_prompt(self):
        system_content = f"{PRIME_DIRECTIVE}\nДОСТУПНЫЕ ИНСТРУМЕНТЫ: {', '.join(self.tools.keys())}."
        if self.bios_knowledge:
            system_content += f"\n\n🛑 БАЗОВЫЕ ИНСТРУКЦИИ (BIOS):\n{self.bios_knowledge}"

        messages = [{"role": "system", "content": system_content}]
        
        if self.conversation_summary:
            messages.append({"role": "system", "content": f"📜 ИСТОРИЯ: {self.conversation_summary}"})
        if self.short_term_memory:
            messages.append({"role": "system", "content": f"🔔 ПОСЛЕДНЕЕ ДЕЙСТВИЕ: {self.short_term_memory}"})

        active = self.planner.get_active_goals()
        if active:
            g = active[0]
            step = next((s for s in g['subgoals'] if not s['done']), None)
            step_txt = step['text'] if step else "Финализация"
            
            goal_block = f"🎯 ЦЕЛЬ: {g['goal']}\n👉 ТЕКУЩИЙ ЭТАП: {step_txt}"
            messages.append({"role": "user", "content": goal_block})
            
            rag = self.memory.get_relevant_context(step_txt, k=1)
            if rag: messages.append({"role": "system", "content": f"📚 СПРАВКА:\n{rag}"})

        messages.extend(self.recent_history[-3:])
        return messages

    def _extract_json(self, text):
        """
        🔥 УСИЛЕННЫЙ ПАРСЕР 🔥
        Понимает JSON и Python Dict (с тройными кавычками).
        """
        # 1. Очистка
        text = re.sub(r"```json|```", "", text).strip()
        
        # 2. Поиск границ
        start = text.find('{')
        end = text.rfind('}') + 1
        
        if start != -1 and end != -1:
            json_str = text[start:end]
            
            # Попытка А: Стандартный JSON
            try: return json.loads(json_str)
            except: pass
            
            # Попытка Б: Python AST (для тройных кавычек)
            try: return ast.literal_eval(json_str)
            except: pass
            
            # Попытка В: Исправление булевых значений
            try:
                fixed = json_str.replace("True", "true").replace("False", "false")
                return json.loads(fixed)
            except: pass

        return None

    def _extract_thought(self, text):
        match = re.search(r"<think>(.*?)</think>", text, re.DOTALL)
        return match.group(1).strip() if match else "Нет мыслей."

    def _extract_code(self, text):
        match = re.search(r"```python(.*?)```", text, re.DOTALL)
        if match: return match.group(1).strip()
        if "class " in text or "def " in text: return text.strip()
        return ""

    def _query_llm_stream(self, llm, messages, color=Fore.CYAN):
        print(color, end="", flush=True) 
        full_response = ""
        params = self.evo_opt.get_params()
        print(Fore.BLACK + f" [EVO: T={params['temperature']:.2f}] ", end="")

        try: 
            stream = llm.create_chat_completion(
                messages=messages, stream=True, max_tokens=8192, 
                temperature=params['temperature'], top_k=params['top_k'], repeat_penalty=params['repeat_penalty']
            )
            for chunk in stream:
                delta = chunk['choices'][0]['delta'].get('content', "")
                if delta: print(delta, end="", flush=True); full_response += delta
        except KeyboardInterrupt: raise 
        except Exception as e: print(Fore.RED + f"❌ LLM Error: {e}")
        print(Style.RESET_ALL + "\n")
        return full_response

    def _write_log(self, message: str):
        log_path = config.DIR_HISTORY / "debug_log.txt"
        with open(log_path, 'a', encoding='utf-8') as f: f.write(f"{datetime.now()} {message}\n")

    def _append_to_journal(self, cycle, thoughts, packet, result, reflection):
        journal_path = config.DIR_RESEARCH / "journal.md"
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        safe_result = str(result)[:500].replace("\n", " ")
        entry = (f"\n---\n## 🔄 ЦИКЛ #{cycle} [{timestamp}]\n**🎯 Цель:** {packet.objective}\n\n"
                 f"### 🧠 Мысли:\n{thoughts}\n\n### 🛠 Действие ({packet.tool_name}):\n"
                 f"Теория: {packet.theory}\nResult: {safe_result}...\n\n### 🪞 Рефлексия:\n{reflection}\n")
        try:
            with open(journal_path, 'a', encoding='utf-8') as f: f.write(entry)
        except: pass

    def _checkpoint(self):
        save_full_state(self, config.DIR_HISTORY)

    def run(self):
        self.running = True
        try:
            while self.running:
                try:
                    self.cycle_count += 1
                    self._compress_history()
                    
                    goals = self.planner.get_active_goals()
                    if not goals: 
                        print(Fore.YELLOW + "Цели выполнены.")
                        break
                    
                    goal = goals[0]
                    print(Fore.YELLOW + f"\n--- 🔄 ЦИКЛ #{self.cycle_count} ---")
                    self._checkpoint()

                    # 1. АРХИТЕКТОР
                    packet = StrictPacket(task_id=str(self.cycle_count), objective=goal['goal'])
                    context_start = self.memory.get_relevant_context(packet.objective)
                    llm_thinker = self.model_manager.get_model("THINKER")

                    final_messages = self._prepare_prompt() 
                    tot_instruction = AdvancedCognition.tree_of_thought_prompt(packet.objective, context_start)
                    
                    if final_messages[-1]["role"] == "user":
                        final_messages[-1]["content"] += f"\n\n{tot_instruction}"
                    else:
                        final_messages.append({"role": "user", "content": tot_instruction})

                    self.recent_history.append({"role": "user", "content": final_messages[-1]["content"]})

                    print(Fore.WHITE + "\n🧠 [АРХИТЕКТОР] Думает...")
                    full_content = self._query_llm_stream(llm_thinker, final_messages, Fore.CYAN)
                    self.recent_history.append({"role": "assistant", "content": full_content})
                    
                    current_thoughts = self._extract_thought(full_content)
                    
                    # 🔥 Используем новый парсер
                    data = self._extract_json(full_content)
                    
                    if not data:
                        print(Fore.RED + "⚠️ JSON не найден или поврежден.")
                        self.short_term_memory = "ОШИБКА: Твой ответ не содержал валидного JSON. Попробуй еще раз, следуя формату."
                        continue

                    packet.theory = data.get('theory', '')
                    packet.tool_name = data.get('tool_name', 'NONE')
                    packet.target_filepath = data.get('target_filepath', '')
                    packet.tool_query = data.get('tool_query', '')
                    packet.risk_score = float(data.get('risk_score', 0.5))

                    self._checkpoint()

                    # 2. ВАЛИДАЦИЯ
                    is_valid, reason = AdvancedCognition.neurosymbolic_validate(packet)
                    if not is_valid:
                        print(Fore.RED + f"🛑 БЛОКИРОВКА: {reason}")
                        self.short_term_memory = f"ДЕЙСТВИЕ ЗАБЛОКИРОВАНО: {reason}"
                        continue

                    # 3. ВЫПОЛНЕНИЕ
                    execution_result = "Ничего не сделано"
                    
                    if packet.tool_name == "CODE_MANAGER" and packet.target_filepath:
                        # Если это просто запись (как в твоем случае с новым классом) - пишем сразу
                        # Если нужно сгенерировать тело кода через LLM - вызываем CODER
                        if packet.tool_query and "def " in packet.tool_query or "class " in packet.tool_query:
                             # Если агент уже дал код в tool_query - пишем его
                             print(Fore.BLUE + f"\n💻 [КОДЕР] Запись предложенного кода: {packet.target_filepath}")
                             path = self.security.validate_path(packet.target_filepath)
                             res = self.tools["CODE_MANAGER"].write_code(path, packet.tool_query)
                             execution_result = f"{res}"
                        else:
                             # Иначе просим Кодера написать
                             print(Fore.BLUE + f"\n💻 [КОДЕР] Генерирует код: {packet.target_filepath}")
                             llm_coder = self.model_manager.get_model("CODER")
                             real_architecture = AdvancedCognition._scan_agent_codebase()
                             code_prompt = f"{PRIME_DIRECTIVE}\nЗАДАЧА: {packet.theory}\nАРХИТЕКТУРА:\n{real_architecture}\nНАПИШИ КОД ДЛЯ {packet.target_filepath}."
                             code_resp = self._query_llm_stream(llm_coder, [{"role": "user", "content": code_prompt}], Fore.GREEN)
                             code = self._extract_code(code_resp)
                             if code:
                                path = self.security.validate_path(packet.target_filepath)
                                res = self.tools["CODE_MANAGER"].write_code(path, code)
                                execution_result = f"{res}"
                                self.planner.mark_subgoal_done(goal['id'])
                             else: execution_result = "Ошибка генерации кода"

                    elif packet.tool_name == "EXECUTE":
                        execution_result = self.tools["EXECUTE"].execute_file(packet.target_filepath)
                    
                    elif packet.tool_name == "ANALYZE_STRUCT":
                        print(Fore.MAGENTA + f"\n🔍 [СКАНЕР] Анализ архитектуры...")
                        execution_result = self.tools["ANALYZE_STRUCT"].scan() 
                        self.memory.add_insight(f"STRUCTURE:\n{execution_result}")
                        
                    elif packet.tool_name == "BACKUP":
                        print(Fore.MAGENTA + f"\n💾 [БЭКАП] Создание копии...")
                        execution_result = self.tools["BACKUP"].create_backup()

                    elif packet.tool_name in ["SEARCH", "WEB", "FILE", "CREATIVE"]:
                        if packet.tool_name == "SEARCH": execution_result = self.tools["SEARCH"].search(packet.tool_query)
                        elif packet.tool_name == "WEB": execution_result = self.tools["WEB"].visit(packet.tool_query)
                        elif packet.tool_name == "FILE": execution_result = self.tools["FILE"].read(packet.target_filepath)
                        elif packet.tool_name == "CREATIVE": execution_result = str(self.tools["CREATIVE"].generate_variants(packet.tool_query))

                    # 4. РЕФЛЕКСИЯ
                    print(Fore.YELLOW + "\n🪞 [РЕФЛЕКСИЯ]...")
                    reflection = SelfReflection.analyze_action(packet.theory, packet.tool_name, str(execution_result), llm_thinker)
                    self._append_to_journal(self.cycle_count, current_thoughts, packet, execution_result, reflection)

                    self.short_term_memory = f"Действие: {packet.tool_name}. Итог: {str(execution_result)[:200]}..."
                    gc.collect()
                    time.sleep(1)
                    self._checkpoint()

                except Exception as e:
                    print(Fore.RED + f"\n🚨 СБОЙ: {e}")
                    self.short_term_memory = f"СБОЙ: {e}"
                    time.sleep(5)
                    continue 
                
        except KeyboardInterrupt:
            print(Style.RESET_ALL + "\n⚠️ Прерывание...")
            save_full_state(self, config.DIR_HISTORY)
            sys.exit(0)

if __name__ == "__main__":
    MiniAGI().run()