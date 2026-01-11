import os
import sys
import logging
from pathlib import Path
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

env_path = Path('.') / '.env'
if env_path.exists():
    load_dotenv(env_path)
    logger.info(f"Configuration loaded from {env_path}")
else:
    logger.info(".env file not found, using environment variables")

class Config:
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
    ENCRYPTION_KEY = os.getenv('ENCRYPTION_KEY')
    USER_TOKENS_FILE = os.getenv('USER_TOKENS_FILE', 'user_tokens.json')
    ENCRYPTION_KEY_FILE = os.getenv('ENCRYPTION_KEY_FILE', '.encryption_key')
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    MIN_MATURITY_YEARS = float(os.getenv('MIN_MATURITY_YEARS', '1'))
    MAX_MATURITY_YEARS = float(os.getenv('MAX_MATURITY_YEARS', '2'))
    
    @classmethod
    def validate(cls) -> bool:
        errors = []
        
        if not cls.TELEGRAM_BOT_TOKEN:
            print("TELEGRAM_BOT_TOKEN not set")
            print("Create .env file: cp .env.example .env")
            sys.exit(1)
        
        return True
    
    @classmethod
    def print_config(cls) -> None:
        print("\n" + "="*60)
        print("  Bot Configuration")
        print("="*60)
        print()
        print(f"✅ TELEGRAM_BOT_TOKEN: {'set' if cls.TELEGRAM_BOT_TOKEN else '❌ not set'}")
        print(f"🔐 ENCRYPTION_KEY: {'set' if cls.ENCRYPTION_KEY else 'will be generated'}")
        print(f"📁 USER_TOKENS_FILE: {cls.USER_TOKENS_FILE}")
        print(f"🔑 ENCRYPTION_KEY_FILE: {cls.ENCRYPTION_KEY_FILE}")
        print(f"📊 LOG_LEVEL: {cls.LOG_LEVEL}")
        print(f"📅 Maturity period: {cls.MIN_MATURITY_YEARS}-{cls.MAX_MATURITY_YEARS} years")
        print()
        print("="*60 + "\n")

Config.validate()

