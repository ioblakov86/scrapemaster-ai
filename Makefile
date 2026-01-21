# Makefile for ScrapeMaster AI project

.PHONY: help build-backend build-frontend run-dev run-docker clean

# Display help
help:
	@echo "Makefile for ScrapeMaster AI project"
	@echo ""
	@echo "Usage:"
	@echo "  make build-backend     Build the Go backend"
	@echo "  make build-frontend    Build the Python frontend"
	@echo "  make run-dev          Run development environment"
	@echo "  make run-docker       Run with Docker Compose"
	@echo "  make clean            Clean build artifacts"
	@echo ""

# Build the Go backend
build-backend:
	cd backend && go build -o bin/server main.go

# Build the Python frontend (just install dependencies)
build-frontend:
	cd frontend && pip install -r requirements.txt

# Run development environment (requires services to be running separately)
run-dev:
	@echo "Starting development environment..."
	@echo "Make sure PostgreSQL is running before starting the services."
	@echo "Starting backend..."
	cd backend && go run main.go &

# Run with Docker Compose
run-docker:
	docker-compose up --build

# Clean build artifacts
clean:
	rm -f backend/bin/server
	rm -rf backend/vendor