import hashlib
import hmac
import os
try:
    from cryptography.fernet import Fernet
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import rsa, padding
except ImportError:
    print("⚠️ Криптография не установлена. Введите: pip install cryptography")
    Fernet = None

class CryptoModule:
    """
    Модуль криптографической защиты данных.
    Разработан Агентом для защиты внутренней памяти.
    """
    def __init__(self, key=None):
        if not Fernet:
            raise ImportError("Библиотека cryptography не найдена.")
            
        if key is None:
            key = Fernet.generate_key()
        self.cipher_suite = Fernet(key)
        # Генерируем ключи для подписи
        self.private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.public_key = self.private_key.public_key()

    def encrypt_text(self, text):
        return self.cipher_suite.encrypt(text.encode()).decode()

    def decrypt_text(self, encrypted_text):
        return self.cipher_suite.decrypt(encrypted_text.encode()).decode()

    def generate_hash(self, data):
        return hashlib.sha256(data.encode()).hexdigest()