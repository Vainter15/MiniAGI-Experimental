import numpy as np

def godel_machines_algorithm(input_data):
    """Проверяет уровень риска перед действием"""
    if isinstance(input_data, np.ndarray) and input_data.size > 0:
        risk = np.mean(input_data)
        if risk > 0.8: # Порог безопасности
            print(f"⛔ Godel Machine: Риск {risk} слишком высок. Действие отменено.")
            return None
    return "PROCEED"