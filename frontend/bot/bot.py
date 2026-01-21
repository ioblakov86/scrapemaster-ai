from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
import asyncio
import logging
import os
from dotenv import load_dotenv
import aiohttp
import json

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

async def send_to_backend(announcement_data):
    """Send processed announcement data to backend"""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{BACKEND_URL}/announcements", json=announcement_data) as response:
                if response.status == 201:
                    return True
                else:
                    logging.error(f"Failed to send to backend: {response.status}")
                    return False
    except Exception as e:
        logging.error(f"Error sending to backend: {e}")
        return False

async def main():
    """Main function to start the bot"""
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())