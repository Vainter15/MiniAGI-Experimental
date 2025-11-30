import json

class SelfReflection:
    @staticmethod
    def analyze_action(theory: str, tool: str, result: str, llm_client) -> str:
        prompt = f"""
        ПЛАН: {theory}
        РЕЗУЛЬТАТ: {result[:500]}
        Успешно? Верни JSON: {{"success": true, "msg": "..."}}
        """
        try:
            resp = llm_client.create_chat_completion([{"role": "user", "content": prompt}])
            content = resp['choices'][0]['message']['content']
            start, end = content.find('{'), content.rfind('}') + 1
            data = json.loads(content[start:end])
            return ("✅" if data['success'] else "⚠️") + " " + data.get('msg', '')
        except: return "❓ Анализ завершен."