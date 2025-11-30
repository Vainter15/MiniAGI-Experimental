import itertools
import random

class CreativeEngine:
    """
    Модуль генерации вариантов и креативных перестановок.
    Создан Агентом для расширения пространства поиска решений.
    """
    
    @staticmethod
    def generate_variants(text, n=5, limit_words=6):
        """
        Генерирует n вариантов текста.
        limit_words: ограничение, чтобы не взорвать память факториалом.
        """
        words = text.split()
        
        # Защита от переполнения памяти (если слов слишком много)
        if len(words) > limit_words:
            # Если фраза длинная, берем случайные перестановки, а не все
            return CreativeEngine._random_shuffle_variants(words, n)
            
        try:
            # Генерация всех возможных комбинаций
            all_combinations = list(itertools.permutations(words, len(words)))
            
            # Если вариантов меньше, чем n, берем все
            count = min(n, len(all_combinations))
            selected = random.sample(all_combinations, count)
            
            return [' '.join(comb) for comb in selected]
        except Exception as e:
            return [f"Ошибка генерации: {e}"]

    @staticmethod
    def _random_shuffle_variants(words, n):
        variants = set()
        attempts = 0
        while len(variants) < n and attempts < n * 5:
            temp = words.copy()
            random.shuffle(temp)
            variants.add(' '.join(temp))
            attempts += 1
        return list(variants)

# Тест для проверки (при импорте не выполняется)
if __name__ == "__main__":
    print(CreativeEngine.generate_variants("agi system update", n=3))