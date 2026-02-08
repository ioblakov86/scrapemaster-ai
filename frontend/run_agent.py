#!/usr/bin/env python3
"""
Entry point for the scraping agent
"""

import asyncio
from agent import run_agent

if __name__ == "__main__":
    asyncio.run(run_agent())