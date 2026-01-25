from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
import asyncio
import logging
import os
from dotenv import load_dotenv
import aiohttp
import json
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + '/../')

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)

# Initialize bot and dispatcher
bot = Bot(token=os.getenv('TELEGRAM_BOT_TOKEN'))
dp = Dispatcher()

# Base URL for backend API
BACKEND_URL = os.getenv('BACKEND_URL', 'http://localhost:8080/api/v1')

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    """Start command handler"""
    welcome_text = (
        "Welcome to ScrapeMaster AI!\n\n"
        "I can help you find buy/sell announcements.\n\n"
        "Available commands:\n"
        "/search [query] - Search for announcements\n"
        "/recent - Get recent announcements\n"
        "/channels - List monitored channels\n"
        "/addchannel [username] - Add a channel to monitor\n"
        "/removechannel [username] - Remove a channel from monitoring\n"
        "/setperiod [username] [minutes] - Set scraping period for a channel\n"
        "/scrape - Manually trigger scraping of all tracked channels\n"
        "/help - Show this help message"
    )
    await message.answer(welcome_text)

@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    """Help command handler"""
    help_text = (
        "ScrapeMaster AI Help:\n\n"
        "/search [query] - Search for announcements by keyword\n"
        "/recent - Get latest announcements\n"
        "/channels - List monitored channels\n"
        "/addchannel [username] - Add a channel to monitor\n"
        "/removechannel [username] - Remove a channel from monitoring\n"
        "/setperiod [username] [minutes] - Set scraping period for a channel\n"
        "/scrape - Manually trigger scraping of all tracked channels\n"
        "/start - Show welcome message\n"
        "/help - Show this help message"
    )
    await message.answer(help_text)

@dp.message(Command("recent"))
async def cmd_recent(message: types.Message):
    """Get recent announcements"""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{BACKEND_URL}/announcements?limit=5") as response:
                if response.status == 200:
                    announcements = await response.json()

                    if announcements:
                        response_text = "Recent announcements:\n\n"
                        for ann in announcements:
                            response_text += f"• {ann.get('category', 'N/A')} - {ann.get('price', 'N/A')}\n"
                            response_text += f"  Source: {ann.get('source', 'N/A')}\n\n"
                    else:
                        response_text = "No recent announcements found."

                    await message.answer(response_text)
                else:
                    await message.answer("Error retrieving announcements.")
    except Exception as e:
        logging.error(f"Error in cmd_recent: {e}")
        await message.answer("An error occurred while retrieving announcements.")

@dp.message(Command("search"))
async def cmd_search(message: types.Message):
    """Search for announcements"""
    query = message.text.split(maxsplit=1)[1] if len(message.text.split()) > 1 else ""

    if not query:
        await message.answer("Please provide a search query. Usage: /search [keyword]")
        return

    try:
        # Prepare search parameters
        params = {'category': query}

        async with aiohttp.ClientSession() as session:
            async with session.get(f"{BACKEND_URL}/announcements/search", params=params) as response:
                if response.status == 200:
                    announcements = await response.json()

                    if announcements:
                        response_text = f"Search results for '{query}':\n\n"
                        for ann in announcements[:5]:  # Limit to 5 results
                            response_text += f"• {ann.get('category', 'N/A')} - {ann.get('price', 'N/A')}\n"
                            response_text += f"  Source: {ann.get('source', 'N/A')}\n\n"
                    else:
                        response_text = f"No announcements found for '{query}'."

                    await message.answer(response_text)
                else:
                    await message.answer("Error searching for announcements.")
    except Exception as e:
        logging.error(f"Error in cmd_search: {e}")
        await message.answer("An error occurred while searching for announcements.")

@dp.message(Command("channels"))
async def cmd_channels(message: types.Message):
    """List monitored channels"""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{BACKEND_URL}/tracked-channels") as response:
                if response.status == 200:
                    channels = await response.json()
                    active_channels = [ch for ch in channels if ch.get('is_active', True)]

                    if active_channels:
                        response_text = "Monitored channels:\n"
                        for ch in active_channels:
                            period_days = ch.get('scraping_period', 10080) // 1440  # Convert minutes to days
                            response_text += f"• @{ch['channel_username']} (every {period_days} days)\n"
                    else:
                        response_text = "No channels are currently being monitored."
                else:
                    response_text = "Error retrieving monitored channels."

                await message.answer(response_text)
    except Exception as e:
        logging.error(f"Error in cmd_channels: {e}")
        await message.answer("An error occurred while retrieving monitored channels.")

@dp.message(Command("addchannel"))
async def cmd_add_channel(message: types.Message):
    """Add a channel to monitor"""
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer("Please provide a channel username. Usage: /addchannel [username]")
        return

    channel_username = parts[1]

    # Remove @ if present
    if channel_username.startswith('@'):
        channel_username = channel_username[1:]

    try:
        # Add channel to backend
        channel_data = {
            'channel_username': channel_username,
            'scraping_period': 10080,  # Default to 1 week (10080 minutes)
            'is_active': True
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(f"{BACKEND_URL}/tracked-channels", json=channel_data) as response:
                if response.status in [200, 201]:
                    await message.answer(f"Added channel @{channel_username} to monitoring list with default 1-week period.")
                else:
                    await message.answer(f"Failed to add channel @{channel_username}. Error: {response.status}")
    except Exception as e:
        logging.error(f"Error in cmd_add_channel: {e}")
        await message.answer(f"An error occurred while adding channel @{channel_username}.")

@dp.message(Command("removechannel"))
async def cmd_remove_channel(message: types.Message):
    """Remove a channel from monitoring"""
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer("Please provide a channel username. Usage: /removechannel [username]")
        return

    channel_username = parts[1]

    # Remove @ if present
    if channel_username.startswith('@'):
        channel_username = channel_username[1:]

    try:
        # Find the channel in backend
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{BACKEND_URL}/tracked-channels/username/{channel_username}") as response:
                if response.status == 200:
                    channel = await response.json()
                    channel_id = channel['id']

                    # Delete the channel
                    async with session.delete(f"{BACKEND_URL}/tracked-channels/{channel_id}") as del_response:
                        if del_response.status == 200:
                            await message.answer(f"Removed channel @{channel_username} from monitoring list.")
                        else:
                            await message.answer(f"Failed to remove channel @{channel_username}. Error: {del_response.status}")
                else:
                    await message.answer(f"Channel @{channel_username} is not in the monitoring list.")
    except Exception as e:
        logging.error(f"Error in cmd_remove_channel: {e}")
        await message.answer(f"An error occurred while removing channel @{channel_username}.")

@dp.message(Command("setperiod"))
async def cmd_set_period(message: types.Message):
    """Set scraping period for a channel"""
    parts = message.text.split()
    if len(parts) < 3:
        await message.answer("Please provide channel username and period in minutes. Usage: /setperiod [username] [minutes]")
        return

    channel_username = parts[1]
    try:
        period_minutes = int(parts[2])
    except ValueError:
        await message.answer("Period must be a number. Usage: /setperiod [username] [minutes]")
        return

    # Remove @ if present
    if channel_username.startswith('@'):
        channel_username = channel_username[1:]

    try:
        # Find the channel in backend
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{BACKEND_URL}/tracked-channels/username/{channel_username}") as response:
                if response.status == 200:
                    channel = await response.json()
                    channel_id = channel['id']

                    # Update the channel's scraping period
                    update_data = {
                        'scraping_period': period_minutes,
                        'is_active': True
                    }

                    async with session.put(f"{BACKEND_URL}/tracked-channels/{channel_id}", json=update_data) as put_response:
                        if put_response.status == 200:
                            period_days = period_minutes // 1440  # Convert minutes to days
                            await message.answer(f"Updated scraping period for @{channel_username} to {period_days} days ({period_minutes} minutes).")
                        else:
                            await message.answer(f"Failed to update period for @{channel_username}. Error: {put_response.status}")
                else:
                    await message.answer(f"Channel @{channel_username} is not in the monitoring list. Add it first with /addchannel.")
    except Exception as e:
        logging.error(f"Error in cmd_set_period: {e}")
        await message.answer(f"An error occurred while updating period for channel @{channel_username}.")

@dp.message(Command("scrape"))
async def cmd_scrape(message: types.Message):
    """Manually trigger scraping of all tracked channels"""
    try:
        # Import here to avoid circular imports
        from utils.scraper import TelegramScraper

        scraper = TelegramScraper()
        if await scraper.connect():
            await message.answer("Starting manual scraping of all tracked channels...")
            await scraper.scrape_tracked_channels()
            await message.answer("Manual scraping completed.")
            await scraper.close()
        else:
            await message.answer("Failed to connect to Telegram API for scraping.")
    except Exception as e:
        logging.error(f"Error in cmd_scrape: {e}")
        await message.answer("An error occurred while starting manual scraping.")

async def process_with_ai(text):
    """Send text to AI for processing and return structured data"""
    import openai

    client = openai.AsyncOpenAI(api_key=os.getenv('OPENAI_API_KEY'))

    prompt = f"Extract from the text: 1. Product, 2. Price, 3. Type (Buy/Sell). Return strictly JSON. Text: {text}"

    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=500
        )

        # Parse the AI response
        ai_response = response.choices[0].message.content

        # Attempt to extract JSON from the response
        start_idx = ai_response.find('{')
        end_idx = ai_response.rfind('}') + 1

        if start_idx != -1 and end_idx != 0:
            json_str = ai_response[start_idx:end_idx]
            data = json.loads(json_str)
            return data
        else:
            # If no JSON found, return the raw response
            return {"raw_response": ai_response}

    except Exception as e:
        logging.error(f"Error processing with AI: {e}")
        return {"error": str(e)}

async def start_scraper():
    """Start the scraping functionality"""
    from utils.scraper import run_scraper_cycle

    if os.getenv('TELEGRAM_API_ID') and os.getenv('TELEGRAM_API_HASH'):
        # Run the scraper cycle with default 30-minute intervals
        await run_scraper_cycle(interval_minutes=30)

async def main():
    """Main function to start the bot and scraper"""
    # Start the scraper in the background
    scraper_task = asyncio.create_task(start_scraper())

    # Start the bot
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())