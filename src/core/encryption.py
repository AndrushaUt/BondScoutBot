import os
import logging
from pathlib import Path
from cryptography.fernet import Fernet

logger = logging.getLogger(__name__)

class TokenEncryption:
    def __init__(self, key_file: str | None = None):
        if key_file is None:
            try:
                from src.core.config import Config
                key_file = Config.ENCRYPTION_KEY_FILE
            except ImportError:
                key_file = ".encryption_key"
        
        self.key_file = key_file
        self.key = self._load_or_generate_key()
        self.cipher = Fernet(self.key)
    
    def _load_or_generate_key(self) -> bytes:
        env_key = os.environ.get('ENCRYPTION_KEY')
        if env_key:
            try:
                Fernet(env_key.encode())
                logger.info("Using encryption key from env")
                return env_key.encode()
            except Exception:
                logger.warning("Invalid key in env variable")
        
        if os.path.exists(self.key_file):
            try:
                with open(self.key_file, 'rb') as f:
                    key = f.read()
                Fernet(key)
                return key
            except Exception as e:
                logger.error(f"Failed to load key: {e}")
        
        key = Fernet.generate_key()
        try:
            with open(self.key_file, 'wb') as f:
                f.write(key)
            os.chmod(self.key_file, 0o600)
            logger.info(f"Generated new key in {self.key_file}")
        except Exception as e:
            logger.error(f"Failed to save key: {e}")
        
        return key
    
    def encrypt(self, data: str) -> str:
        encrypted = self.cipher.encrypt(data.encode())
        return encrypted.decode()
    
    def decrypt(self, encrypted_data: str) -> str:
        decrypted = self.cipher.decrypt(encrypted_data.encode())
        return decrypted.decode()
    
    def get_key_string(self) -> str:
        return self.key.decode()
    
    @staticmethod
    def generate_new_key() -> str:
        return Fernet.generate_key().decode()

