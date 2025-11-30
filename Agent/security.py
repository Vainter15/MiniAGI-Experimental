import ast
import os
from pathlib import Path
import config 

class SecuritySandbox:
    BLACKLIST_IMPORTS = ["shutil", "subprocess", "winreg", "ctypes", "os.system", "socket"]
    BLACKLIST_CALLS = ["rmtree", "remove", "system", "popen", "exec", "eval", "spawn"]

    def __init__(self):
        self.sandbox_dir = config.DIR_SANDBOX

    def scan_code(self, code: str) -> tuple[bool, str]:
        try:
            tree = ast.parse(code)
        except SyntaxError as e: return False, f"Синтаксическая ошибка: {e}"

        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                names = [n.name.split('.')[0] for n in node.names]
                if isinstance(node, ast.ImportFrom) and node.module:
                    names.append(node.module.split('.')[0])
                for mod in names:
                    if mod in self.BLACKLIST_IMPORTS: return False, f"⛔ БЛОКИРОВКА: Импорт '{mod}' запрещен."
            
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name) and node.func.id in self.BLACKLIST_CALLS:
                    return False, f"⛔ БЛОКИРОВКА: Функция '{node.func.id}' запрещена."
        return True, "Безопасно"

    def validate_path(self, user_path: str) -> str:
        """Принудительно направляет любой файл в папку Sandbox"""
        filename = os.path.basename(user_path)
        safe_path = self.sandbox_dir / filename
        return str(safe_path)