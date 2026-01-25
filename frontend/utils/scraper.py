import asyncio
import logging
from datetime import datetime, timedelta
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError
from telethon.tl.types import PeerChannel
import os
from dotenv import load_dotenv
import aiohttp
import json
from ai.processor import process_announcement

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TelegramScraper:
    def __init__(self):
        self.api_id = os.getenv('TELEGRAM_API_ID')
        self.api_hash = os.getenv('TELEGRAM_API_HASH')
        self.phone_number = os.getenv('TELEGRAM_PHONE_NUMBER')
        self.bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.backend_url = os.getenv('BACKEND_URL', 'http://backend:8080/api/v1')

        if not all([self.api_id, self.api_hash, self.phone_number]):
            logger.warning("Telegram API credentials not fully configured. Scraping functionality will be limited.")

        self.client = None
        if self.api_id and self.api_hash:
            # Use file session in the app directory
            self.client = TelegramClient('session_name', self.api_id, self.api_hash)

    async def connect(self):
        """Connect to Telegram"""
        if not self.client:
            logger.error("Telegram client not initialized due to missing credentials")
            return False

        try:
            await self.client.connect()

            if not await self.client.is_user_authorized():
                await self.client.send_code_request(self.phone_number)
                try:
                    code = input('Enter the code sent to your Telegram account: ')
                    await self.client.sign_in(self.phone_number, code)
                except SessionPasswordNeededError:
                    password = input('Two-step verification enabled. Please enter your password: ')
                    await self.client.sign_in(password=password)

            logger.info("Connected to Telegram successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Telegram: {e}")
            return False

    async def scrape_channel_since_date(self, channel_username, since_date=None, limit=50):
        """Scrape messages from a Telegram channel since a specific date"""
        if not self.client:
            logger.error("Cannot scrape without Telegram client")
            return []

        try:
            channel_entity = await self.client.get_entity(channel_username)
            posts = await self.client.get_messages(
                channel_entity,
                limit=limit,
                reverse=True,
                offset_date=since_date
            )

            scraped_messages = []
            for post in posts:
                if post.text:  # Only process posts with text
                    message_data = {
                        'id': post.id,
                        'date': post.date.isoformat() if post.date else None,
                        'text': post.text,
                        'channel': channel_username,
                        'source': f'tg:@{channel_username}'
                    }
                    scraped_messages.append(message_data)

            logger.info(f"Scraped {len(scraped_messages)} messages from @{channel_username} since {since_date}")
            return scraped_messages
        except Exception as e:
            logger.error(f"Failed to scrape channel @{channel_username}: {e}")
            return []

    async def process_and_save_message(self, message_data):
        """Process a message with AI and save to backend"""
        try:
            # Process the raw text with AI to extract structured data
            ai_result = await process_announcement(message_data['text'])

            # Prepare announcement data for saving
            announcement_data = {
                'source': message_data['source'],
                'raw_text': message_data['text'],
                'category': ai_result.get('product', 'Unknown'),
                'price': ai_result.get('price', 'N/A'),
                'contacts': ai_result.get('contacts', 'N/A'),
                'timestamp': int(datetime.now().timestamp())
            }

            # Send to backend
            async with aiohttp.ClientSession() as session:
                async with session.post(f"{self.backend_url}/announcements", json=announcement_data) as response:
                    if response.status == 201:
                        logger.info(f"Saved announcement from {message_data['source']} to database")
                        return True
                    else:
                        logger.error(f"Failed to save announcement: {response.status}")
                        return False
        except Exception as e:
            logger.error(f"Error processing and saving message: {e}")
            return False

    async def get_tracked_channels_from_backend(self):
        """Get list of tracked channels from backend"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.backend_url}/tracked-channels") as response:
                    if response.status == 200:
                        data = await response.json()
                        active_channels = [ch for ch in data if ch.get('is_active', True)]
                        return active_channels
                    else:
                        logger.error(f"Failed to get tracked channels: {response.status}")
                        return []
        except Exception as e:
            logger.error(f"Error getting tracked channels: {e}")
            return []

    async def update_last_scraped_time(self, channel_id):
        """Update the last scraped time for a channel in the backend"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.put(f"{self.backend_url}/tracked-channels/{channel_id}/last-scraped") as response:
                    if response.status == 200:
                        logger.info(f"Updated last scraped time for channel ID {channel_id}")
                        return True
                    else:
                        logger.error(f"Failed to update last scraped time: {response.status}")
                        return False
        except Exception as e:
            logger.error(f"Error updating last scraped time: {e}")
            return False

    async def scrape_tracked_channels(self):
        """Scrape all tracked channels from backend"""
        if not self.client:
            logger.error("Cannot scrape without Telegram client")
            return

        tracked_channels = await self.get_tracked_channels_from_backend()

        if not tracked_channels:
            logger.info("No tracked channels found in backend")
            return

        for channel_info in tracked_channels:
            channel_username = channel_info['channel_username']
            channel_id = channel_info['id']
            scraping_period = channel_info.get('scraping_period', 10080)  # Default to 1 week in minutes
            last_scraped_at = channel_info.get('last_scraped_at')

            # Calculate the date from which to start scraping
            # By default, scrape messages from the last week
            since_date = datetime.now() - timedelta(days=7)

            # If we have a last_scraped_at timestamp, use that instead
            if last_scraped_at:
                since_date = datetime.fromtimestamp(last_scraped_at)

            logger.info(f"Scraping channel: @{channel_username} since {since_date}")

            # Scrape messages from the calculated date
            messages = await self.scrape_channel_since_date(channel_username, since_date=since_date)

            # Process each message
            for message in messages:
                await self.process_and_save_message(message)

            # Update the last scraped time in the backend
            await self.update_last_scraped_time(channel_id)

    async def close(self):
        """Close the Telegram client"""
        if self.client:
            await self.client.disconnect()

# Function to run the scraper periodically
async def run_scraper_cycle(interval_minutes=30):
    """Run scraping cycle at specified intervals"""
    scraper = TelegramScraper()

    # Attempt to connect
    if await scraper.connect():
        try:
            while True:
                logger.info("Starting scraping cycle for tracked channels...")
                await scraper.scrape_tracked_channels()

                logger.info(f"Waiting {interval_minutes} minutes until next cycle...")
                await asyncio.sleep(interval_minutes * 60)
        except KeyboardInterrupt:
            logger.info("Scraper stopped by user")
        finally:
            await scraper.close()
    else:
        logger.error("Could not start scraper due to connection issues")

if __name__ == "__main__":
    # Example usage
    asyncio.run(run_scraper_cycle(interval_minutes=30))