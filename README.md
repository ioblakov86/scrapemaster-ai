# ScrapeMaster AI

An arbitrage bot for monitoring Telegram channels/chats and web resources to find buy/sell announcements. AI analyzes text, extracts essence (product, price, contact) and stores in a structured database. Access to the database is provided through a Telegram bot.

## Architecture

The project is divided into two microservices:

1. **Backend (Go)**: Data scraping, storage in DB (PostgreSQL), subscription management and API.
2. **Frontend/Bot (Python)**: User interface in Telegram, sending requests to AI (OpenAI/Anthropic) for text parsing, displaying data.

## Features

### Data Collection and Processing (Go)
- Scraping: Monitoring specified sources
- Storage: Saving announcements to table: id, source, raw_text, category, price, contacts, timestamp

### Data Analysis (AI + Python)
- Bot sends "raw" ad text to AI (GPT-4o-mini via OpenRouter API)
- Prompt: "Extract from the text: 1. Product, 2. Price, 3. Type (Buy/Sell). Return strictly JSON"
- Structured data returned to Go backend for recording

### Monetization
- Free tier: Access to ads with 24-hour delay or limit of 5 views per day
- Paid tier: Real-time access, filters by categories

## Tech Stack
- Backend: Go (Echo or Gin), PostgreSQL
- Frontend/Bot: Python (aiogram 3.x), OpenAI API
- Infrastructure: Docker, Docker Compose, Git

## Development Stages
1. Stage 1: Setting up Go backend with basic announcement table
2. Stage 2: Writing Python bot that accepts text and runs it through AI
3. Stage 3: Setting up Docker and service integration