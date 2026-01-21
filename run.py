#!/usr/bin/env python3
import sys
import logging
import asyncio
import time
import signal

from src.core.config import Config
from src.bot.main import main

logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL),
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

Config.print_config()

shutdown_event = asyncio.Event()

def signal_handler(signum, frame):
    """Handle shutdown signals gracefully"""
    signal_name = signal.Signals(signum).name
    logger.info(f"Received {signal_name}, initiating graceful shutdown...")
    shutdown_event.set()

if __name__ == '__main__':
    signal.signal(signal.SIGTERM, signal_handler)
    signal.signal(signal.SIGINT, signal_handler)
    
    retries = 0
    while retries < 3:
        try:
            asyncio.run(main(shutdown_event))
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

