#!/usr/bin/env python3
"""
Agent module for distributed scraping tasks
"""

import asyncio
import logging
import os
from dotenv import load_dotenv
from utils.scraper import TelegramScraper

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def run_agent():
    """Run the scraping agent"""
    logger.info("Starting scraping agent...")
    
    scraper = TelegramScraper()
    
    # Attempt to connect
    if await scraper.connect():
        try:
            logger.info("Agent connected to Telegram successfully")
            # Run the scraper cycle with default 30-minute intervals
            await scraper.scrape_tracked_channels()
            logger.info("Agent completed initial scraping cycle")
            
            # Wait before next cycle
            interval_minutes = int(os.getenv('AGENT_INTERVAL_MINUTES', '30'))
            logger.info(f"Agent waiting {interval_minutes} minutes until next cycle...")
            await asyncio.sleep(interval_minutes * 60)
        except KeyboardInterrupt:
            logger.info("Agent stopped by user")
        finally:
            await scraper.close()
    else:
        logger.error("Could not start agent due to connection issues")

if __name__ == "__main__":
    asyncio.run(run_agent())