import os
import ast
import networkx as nx

class ProjectStructureTool:
    """
    [ИЗ ВЕРСИИ v15]
    Модуль самоанализа. Позволяет ИИ видеть архитектуру проекта, 
    а не просто список файлов. Не зависит от версии ядра.
    """
    def __init__(self, root_dir="."):
        self.root_dir = root_dir

    def scan(self) -> str:
        """Сканирует python-файлы и строит карту импортов."""
        graph = nx.DiGraph()
        target_dir = os.path.join(self.root_dir, "agent") 
        if not os.path.exists(target_dir): target_dir = self.root_dir
        
        py_files = []
        for root, _, files in os.walk(target_dir):
            for file in files:
                if file.endswith(".py"):
                    full_path = os.path.join(root, file)
                    rel_path = os.path.relpath(full_path, self.root_dir).replace("\\", "/")
                    py_files.append((rel_path, full_path))

        if not py_files: return "⚠️ Python-файлы не найдены."

        # Анализ через AST
        for rel_path, full_path in py_files:
            graph.add_node(rel_path)
            try:
                with open(full_path, "r", encoding="utf-8") as f:
                    tree = ast.parse(f.read())
                
                for node in ast.walk(tree):
                    # Ищем "import module" или "from module import..."
                    target = None
                    if isinstance(node, ast.ImportFrom) and node.module:
                        target = node.module.replace(".", "/") + ".py"
                    elif isinstance(node, ast.Import):
                        for name in node.names:
                            target = name.name.replace(".", "/") + ".py"
                    
                    # Если нашли импорт — ищем, есть ли такой файл в проекте
                    if target:
                        # Простая эвристика поиска файла
                        match = next((f for f, _ in py_files if f.endswith(target)), None)
                        if match:
                            graph.add_edge(rel_path, match)
            except:
                pass # Игнорируем ошибки парсинга

        # Генерация отчета
        report = "🔍 АРХИТЕКТУРА ПРОЕКТА (AST-Scan):\n"
        
        # 1. Ядро (на что больше всего ссылаются)
        degrees = sorted(graph.in_degree, key=lambda x: x[1], reverse=True)
        report += "👑 КЛЮЧЕВЫЕ МОДУЛИ (Ядро):\n"
        for node, degree in degrees[:3]:
            if degree > 0: report += f"  - {node} (используют {degree} файлов)\n"

        # 2. Список всех связей
        report += "\n🔗 СВЯЗИ:\n"
        if graph.number_of_edges() == 0:
            report += "  (Явных связей не найдено, модули изолированы)\n"
        else:
            for u, v in graph.edges():
                report += f"  {u} -> {v}\n"

        return report