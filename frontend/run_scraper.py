import asyncio
from utils.scraper import run_scraper_cycle

async def main():
    # Run the scraper cycle with default 30-minute intervals
    await run_scraper_cycle(interval_minutes=30)

if __name__ == "__main__":
    asyncio.run(main())