import os
import requests
import json
import tarfile # 🔥 Нужен для бэкапов
from datetime import datetime
from bs4 import BeautifulSoup
import config

class GoogleSearchTool:
    def __init__(self, key: str, cx: str):
        self.key = key
        self.cx = cx

    def search(self, query: str) -> str:
        if not self.key: return "❌ ОШИБКА: Нет Google API Key."
        try:
            print(f"🌍 Поиск: {query}")
            url = "https://www.googleapis.com/customsearch/v1"
            params = {'key': self.key, 'cx': self.cx, 'q': query, 'num': 3}
            resp = requests.get(url, params=params, timeout=10)
            
            if resp.status_code != 200: return f"Ошибка API: {resp.status_code}"
            
            items = resp.json().get('items', [])
            if not items: return "Ничего не найдено."
            
            results = [{"title": i['title'], "link": i['link'], "snippet": i.get('snippet','')} for i in items]
            return json.dumps(results, ensure_ascii=False)
        except Exception as e: return f"❌ Ошибка поиска: {e}"

class FileManagerTool:
    def __init__(self):
        self.root = config.DIR_SANDBOX

    def read(self, filename: str) -> str:
        path = self.root / os.path.basename(filename)
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return f"[FILE CONTENT]:\n{f.read()}"
        except Exception as e: return f"❌ Ошибка чтения: {e}"

class CodeManagerTool(FileManagerTool):
    def write_code(self, path, content):
        try:
            with open(path, 'w', encoding='utf-8') as f: f.write(content)
            return f"✅ Файл записан: {path}"
        except Exception as e: return f"❌ Ошибка записи: {e}"

class WebScraperTool:
    def visit(self, url: str) -> str:
        try:
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            resp = requests.get(url, headers=headers, timeout=10)
            
            if resp.status_code != 200: return f"❌ Ошибка сайта: {resp.status_code}"

            soup = BeautifulSoup(resp.text, 'html.parser')
            for s in soup(["script", "style", "nav", "footer", "iframe"]): s.decompose()
            
            lines = (line.strip() for line in soup.get_text().splitlines())
            clean_text = '\n'.join(chunk for chunk in lines if chunk)
            
            return clean_text[:3500]
        except Exception as e: return f"❌ Ошибка веба: {e}"

# 🔥 FIX: Добавлен класс для создания бэкапов
class BackupManagerTool:
    """
    Создает .tar.gz архив всего проекта перед опасными изменениями.
    """
    def create_backup(self):
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M')
            backup_name = f"backup_{timestamp}.tar.gz"
            backup_path = config.DIR_HISTORY / "backups" / backup_name
            
            os.makedirs(backup_path.parent, exist_ok=True)
            
            with tarfile.open(backup_path, "w:gz") as tar:
                # Бэкапим Агента и Песочницу
                if (config.PROJECT_ROOT / "Agent").exists():
                    tar.add(config.PROJECT_ROOT / "Agent", arcname="Agent")
                if config.DIR_SANDBOX.exists():
                    tar.add(config.DIR_SANDBOX, arcname="Sandbox")
                    
            return f"✅ Бэкап создан: {backup_name}"
        except Exception as e: return f"❌ Ошибка бэкапа: {e}"