import random

class ArchitectureOptimizer:
    """
    Превращает абстрактные веса в настройки: Temperature, Top_K, Penalty.
    """
    def __init__(self, current_weights=None):
        # [0] -> Temperature, [1] -> Top_K, [2] -> Repeat Penalty
        self.weights = current_weights if current_weights else [0.5, 0.5, 0.5]

    def mutate(self):
        """Вносит небольшие изменения (пока не используется автоматически, но готова)"""
        new_weights = []
        for w in self.weights:
            change = random.uniform(-0.1, 0.1)
            new_val = max(0.0, min(1.0, w + change))
            new_weights.append(new_val)
        self.weights = new_weights
        return self.get_params()

    def get_params(self):
        """Декодирует гены (0.0-1.0) в реальные параметры."""
        w = self.weights
        
        # Temp: 0.1 (строго) - 1.5 (креативно)
        temperature = 0.1 + (w[0] * 1.4) 
        
        # Top_K: 10 - 100
        top_k = int(10 + (w[1] * 90))
        
        # Penalty: 1.0 - 1.5
        repeat_penalty = 1.0 + (w[2] * 0.5)
        
        return {
            "temperature": round(temperature, 2),
            "top_k": top_k,
            "repeat_penalty": round(repeat_penalty, 2),
            "weights": [round(x, 4) for x in w]
        }