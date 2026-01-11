import json
import os
import logging

from src.core.encryption import TokenEncryption

logger = logging.getLogger(__name__)

class UserTokenManager:
    def __init__(self, storage_file: str = "user_tokens.json", encryption_enabled: bool = True):
        self.storage_file = storage_file
        self.encryption_enabled = encryption_enabled
        
        if self.encryption_enabled:
            try:
                self.encryption = TokenEncryption()
            except Exception as e:
                logger.error(f"Encryption init failed: {e}")
                self.encryption_enabled = False
        
        self.tokens = self._load_tokens()
    
    def _load_tokens(self) -> dict:
        if not os.path.exists(self.storage_file):
            return {}
        try:
            with open(self.storage_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load tokens: {e}")
            return {}
    
    def _save_tokens(self) -> None:
        try:
            with open(self.storage_file, 'w') as f:
                json.dump(self.tokens, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save tokens: {e}")
    
    def set_token(self, user_id: int, token: str) -> bool:
        try:
            if self.encryption_enabled:
                self.tokens[str(user_id)] = self.encryption.encrypt(token)
            else:
                self.tokens[str(user_id)] = token
            self._save_tokens()
            return True
        except Exception:
            return False
    
    def get_token(self, user_id: int) -> str | None:
        token = self.tokens.get(str(user_id))
        if not token:
            return None
        
        if self.encryption_enabled:
            try:
                return self.encryption.decrypt(token)
            except Exception as e:
                logger.error(f"Failed to decrypt token for user {user_id}: {e}")
                return None
        return token
    
    def has_token(self, user_id: int) -> bool:
        return str(user_id) in self.tokens
    
    def delete_token(self, user_id: int) -> bool:
        if str(user_id) in self.tokens:
            del self.tokens[str(user_id)]
            self._save_tokens()
            return True
        return False
    
    def get_users_count(self) -> int:
        return len(self.tokens)

