#!/usr/bin/env python3
import sys
import logging
import asyncio
import time

from src.core.config import Config
from src.bot.main import main

logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL),
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

Config.print_config()

if __name__ == '__main__':
    retries = 0
    while retries < 3:
        try:
            asyncio.run(main())
            break
        except KeyboardInterrupt:
            logger.info("Stopped by user")
            sys.exit(0)
        except Exception as e:
            retries += 1
            logger.error(f"Unexpected error (attempt {retries}/3): {e}")
            if retries < 3:
                wait = retries * 5
                logger.info(f"Restarting in {wait}s...")
                time.sleep(wait)
            else:
                logger.critical("Max retries exceeded")
                sys.exit(1)

