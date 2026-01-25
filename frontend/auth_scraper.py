import asyncio
from utils.scraper import TelegramScraper

async def main():
    scraper = TelegramScraper()
    # Connect to Telegram (this will prompt for the code)
    success = await scraper.connect()
    if success:
        print("Successfully connected to Telegram!")
        # Close the connection after successful auth
        await scraper.close()
    else:
        print("Failed to connect to Telegram.")

if __name__ == "__main__":
    asyncio.run(main())