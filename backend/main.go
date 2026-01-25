package main

import (
	"log"
	"net/http"
	"os"

	"github.com/gin-gonic/gin"
	"scrapemaster-backend/config"
	"scrapemaster-backend/models"
	"scrapemaster-backend/routes"
)

func main() {
	// Load configuration
	cfg := config.LoadConfig()

	// Initialize database connection
	db, err := models.ConnectDB(cfg.DBHost, cfg.DBPort, cfg.DBUser, cfg.DBPassword, cfg.DBName)
	if err != nil {
		log.Fatal("Failed to connect to database:", err)
	}

	// Migrate models
	models.Migrate(db)

	// Setup Gin router
	r := gin.Default()

	// Setup routes
	routes.SetupRoutes(r, db)

	// Get port from environment variable or use default
	port := os.Getenv("PORT")
	if port == "" {
		port = "8080"
	}

	// Start server
	log.Printf("Server starting on port %s", port)
	log.Fatal(http.ListenAndServe(":"+port, r))
}