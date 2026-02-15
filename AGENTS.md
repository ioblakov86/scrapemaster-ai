# AGENTS.md - Development Guidelines for ScrapeMaster AI

## Project Overview

ScrapeMaster AI is an arbitrage bot for monitoring Telegram channels and web resources. It consists of:
- **Backend**: Go (Gin web framework, GORM ORM, PostgreSQL)
- **Frontend/Bot**: Python (aiogram 3.x, Telegram bot)

---

## Build, Lint, and Test Commands

### Backend (Go)

```bash
# Navigate to backend
cd backend

# Build the application
go build -o bin/server .

# Run the application
go run .

# Run tests
go test ./...

# Run a single test
go test -v -run TestFunctionName ./handlers/

# Run tests with coverage
go test -cover ./...

# Format code
gofmt -w .

# Run linter (golangci-lint)
golangci-lint run

# Get dependencies
go mod download

# tidy go.mod
go mod tidy
```

### Frontend (Python)

```bash
# Navigate to frontend
cd frontend

# Install dependencies
pip install -r requirements.txt

# Run the bot
python -m bot.bot

# Run the scraper
python run_scraper.py

# Run the agent
python run_agent.py

# Format code (black)
black .

# Sort imports (isort)
isort .

# Run linter (ruff)
ruff check .

# Run type checker (mypy)
mypy .
```

### Docker Compose

```bash
# Build and start all services
docker-compose up --build

# Start services in detached mode
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down

# Rebuild a specific service
docker-compose build backend
docker-compose build frontend
```

---

## Code Style Guidelines

### Go (Backend)

#### Imports

Group imports in the following order:
1. Standard library
2. Third-party packages
3. Internal packages

```go
import (
    "log"
    "net/http"
    "os"

    "github.com/gin-gonic/gin"
    "gorm.io/gorm"

    "scrapemaster-backend/config"
    "scrapemaster-backend/models"
)
```

#### Formatting

- Use `gofmt` or `goimports` for automatic formatting
- Keep lines under 100 characters when practical
- Use tabs for indentation, not spaces

#### Naming Conventions

- **Files**: Use snake_case (e.g., `tracked_channels.go`)
- **Types/Structs**: Use PascalCase (e.g., `Announcement`, `TrackedChannel`)
- **Functions/Variables**: Use camelCase (e.g., `getAnnouncements`, `dbHost`)
- **Constants**: Use PascalCase or SCREAMING_SNAKE_CASE for exported constants
- **Packages**: Use short, lowercase names (e.g., `handlers`, `models`)

#### Error Handling

- Always handle errors explicitly - do not ignore them
- Return meaningful error messages
- Use wrapper errors with context: `fmt.Errorf("failed to connect: %w", err)`
- Log errors before returning when appropriate

```go
// Good
result := db.Find(&announcements)
if result.Error != nil {
    log.Printf("Error retrieving announcements: %v", result.Error)
    c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to retrieve announcements"})
    return
}

// Bad - ignoring error
db.Find(&announcements)
```

#### Types

- Use explicit types for function parameters and return values
- Use Go's zero-value initialization where appropriate
- Prefer interfaces for abstraction

#### HTTP Handlers

Follow this pattern for Gin handlers:

```go
func GetAnnouncements(db *gorm.DB) gin.HandlerFunc {
    return func(c *gin.Context) {
        // 1. Parse and validate query parameters
        // 2. Query database
        // 3. Handle errors
        // 4. Return response
    }
}
```

#### Database

- Use GORM for database operations
- Always check for `gorm.ErrRecordNotFound`
- Use migrations in `Migrate()` function only

---

### Python (Frontend)

#### Imports

Group imports in the following order:
1. Standard library
2. Third-party packages
3. Local application imports

```python
import asyncio
import logging
import os

import aiohttp
from aiogram import Bot, Dispatcher, types
from dotenv import load_dotenv

from utils.scraper import TelegramScraper
```

#### Formatting

- Use Black for formatting (line length: 100)
- Use isort for import sorting

#### Naming Conventions

- **Files**: Use snake_case (e.g., `bot.py`, `scraper_utils.py`)
- **Classes**: Use PascalCase (e.g., `TelegramScraper`, `BotHandler`)
- **Functions/Variables**: Use snake_case (e.g., `get_announcements`, `bot_token`)
- **Constants**: Use UPPER_SNAKE_CASE (e.g., `MAX_RETRIES`, `DEFAULT_TIMEOUT`)

#### Type Hints

Always use type hints for function parameters and return values:

```python
async def get_announcements_from_backend(endpoint: str, params: dict = None) -> list[dict]:
    """Helper function to get announcements from backend."""
    ...
```

#### Error Handling

- Use try/except blocks with specific exception types
- Log errors before re-raising or handling
- Return meaningful error messages to users

```python
# Good
try:
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            return await response.json()
except aiohttp.ClientError as e:
    logging.error(f"Error making HTTP request: {e}")
    return []

# Bad - catching all exceptions
try:
    ...
except:
    pass
```

#### Async/Await

- Always use `async def` for async functions
- Use `asyncio.run()` as entry point
- Properly handle async context managers

#### Environment Variables

- Use `python-dotenv` for loading environment variables
- Never hardcode secrets - use `.env` file
- Load at module level: `load_dotenv()`

---

## General Guidelines

### Git

- Write meaningful commit messages
- Keep commits atomic and focused
- Create feature branches for new features

### Docker

- Never commit `.env` files with secrets
- Use `.dockerignore` to exclude unnecessary files
- Make sure containers are properly configured for production

### Security

- Never expose secrets in logs or error messages
- Validate all user input
- Use parameterized queries for database operations (GORM handles this)
- Keep dependencies updated

---

## Project Structure

```
scrapemaster-ai/
├── backend/
│   ├── config/
│   │   └── config.go
│   ├── handlers/
│   │   ├── handlers.go
│   │   └── tracked_channels.go
│   ├── models/
│   │   ├── models.go
│   │   └── tracked_channels.go
│   ├── routes/
│   │   └── routes.go
│   ├── main.go
│   ├── go.mod
│   ├── go.sum
│   ├── Dockerfile
│   └── bin/
│       └── server
├── frontend/
│   ├── bot/
│   │   └── bot.py
│   ├── utils/
│   │   └── scraper.py
│   ├── agent.py
│   ├── auth_scraper.py
│   ├── run_agent.py
│   ├── run_scraper.py
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```
