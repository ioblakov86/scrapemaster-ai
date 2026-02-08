package handlers

import (
	"net/http"
	"strconv"
	"strings"
	"time"

	"scrapemaster-backend/models"

	"github.com/gin-gonic/gin"
	"gorm.io/gorm"
)

// GetTrackedChannels retrieves all tracked channels
func GetTrackedChannels(db *gorm.DB) gin.HandlerFunc {
	return func(c *gin.Context) {
		var channels []models.TrackedChannel
		page, err := strconv.Atoi(c.Query("page"))
		if err != nil || page < 1 {
			page = 1
		}

		limit, err := strconv.Atoi(c.Query("limit"))
		if err != nil || limit < 1 || limit > 100 {
			limit = 10
		}

		offset := (page - 1) * limit

		result := db.Offset(offset).Limit(limit).Find(&channels)
		if result.Error != nil {
			c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to retrieve tracked channels"})
			return
		}

		c.JSON(http.StatusOK, channels)
	}
}

// GetTrackedChannelByID retrieves a specific tracked channel by ID
func GetTrackedChannelByID(db *gorm.DB) gin.HandlerFunc {
	return func(c *gin.Context) {
		id, err := strconv.ParseUint(c.Param("id"), 10, 32)
		if err != nil {
			c.JSON(http.StatusBadRequest, gin.H{"error": "Invalid channel ID"})
			return
		}

		var channel models.TrackedChannel
		result := db.First(&channel, id)
		if result.Error != nil {
			if result.Error == gorm.ErrRecordNotFound {
				c.JSON(http.StatusNotFound, gin.H{"error": "Tracked channel not found"})
			} else {
				c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error"})
			}
			return
		}

		c.JSON(http.StatusOK, channel)
	}
}

// CreateTrackedChannel adds a new channel to tracking
func CreateTrackedChannel(db *gorm.DB) gin.HandlerFunc {
	return func(c *gin.Context) {
		var channel models.TrackedChannel
		if err := c.ShouldBindJSON(&channel); err != nil {
			c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
			return
		}

		// Set default scraping period to 1 week (10080 minutes) if not provided
		if channel.ScrapingPeriod == 0 {
			channel.ScrapingPeriod = 10080 // 7 days in minutes
		}

		// Ensure channel username doesn't have @ prefix
		channel.ChannelUsername = strings.TrimPrefix(channel.ChannelUsername, "@")

		// Check if channel already exists
		var existingChannel models.TrackedChannel
		result := db.Where("channel_username = ?", channel.ChannelUsername).First(&existingChannel)
		if result.Error == nil {
			// Channel already exists, return it
			c.JSON(http.StatusOK, existingChannel)
			return
		}

		result = db.Create(&channel)
		if result.Error != nil {
			c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to create tracked channel"})
			return
		}

		c.JSON(http.StatusCreated, channel)
	}
}

// UpdateTrackedChannel updates an existing tracked channel
func UpdateTrackedChannel(db *gorm.DB) gin.HandlerFunc {
	return func(c *gin.Context) {
		id, err := strconv.ParseUint(c.Param("id"), 10, 32)
		if err != nil {
			c.JSON(http.StatusBadRequest, gin.H{"error": "Invalid channel ID"})
			return
		}

		var channel models.TrackedChannel
		result := db.First(&channel, id)
		if result.Error != nil {
			if result.Error == gorm.ErrRecordNotFound {
				c.JSON(http.StatusNotFound, gin.H{"error": "Tracked channel not found"})
			} else {
				c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error"})
			}
			return
		}

		var updateData models.TrackedChannel
		if err := c.ShouldBindJSON(&updateData); err != nil {
			c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
			return
		}

		// Update only provided fields
		if updateData.ScrapingPeriod != 0 {
			channel.ScrapingPeriod = updateData.ScrapingPeriod
		}
		channel.IsActive = updateData.IsActive

		result = db.Save(&channel)
		if result.Error != nil {
			c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to update tracked channel"})
			return
		}

		c.JSON(http.StatusOK, channel)
	}
}

// DeleteTrackedChannel removes a channel from tracking
func DeleteTrackedChannel(db *gorm.DB) gin.HandlerFunc {
	return func(c *gin.Context) {
		id, err := strconv.ParseUint(c.Param("id"), 10, 32)
		if err != nil {
			c.JSON(http.StatusBadRequest, gin.H{"error": "Invalid channel ID"})
			return
		}

		var channel models.TrackedChannel
		result := db.First(&channel, id)
		if result.Error != nil {
			if result.Error == gorm.ErrRecordNotFound {
				c.JSON(http.StatusNotFound, gin.H{"error": "Tracked channel not found"})
			} else {
				c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error"})
			}
			return
		}

		result = db.Delete(&channel)
		if result.Error != nil {
			c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to delete tracked channel"})
			return
		}

		c.JSON(http.StatusOK, gin.H{"message": "Tracked channel deleted successfully"})
	}
}

// GetTrackedChannelByUsername retrieves a tracked channel by username
func GetTrackedChannelByUsername(db *gorm.DB) gin.HandlerFunc {
	return func(c *gin.Context) {
		username := c.Param("username")
		username = strings.TrimPrefix(username, "@")

		var channel models.TrackedChannel
		result := db.Where("channel_username = ?", username).First(&channel)
		if result.Error != nil {
			if result.Error == gorm.ErrRecordNotFound {
				c.JSON(http.StatusNotFound, gin.H{"error": "Tracked channel not found"})
			} else {
				c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error"})
			}
			return
		}

		c.JSON(http.StatusOK, channel)
	}
}

// UpdateLastScraped updates the last scraped timestamp for a channel
func UpdateLastScraped(db *gorm.DB) gin.HandlerFunc {
	return func(c *gin.Context) {
		id, err := strconv.ParseUint(c.Param("id"), 10, 32)
		if err != nil {
			c.JSON(http.StatusBadRequest, gin.H{"error": "Invalid channel ID"})
			return
		}

		var channel models.TrackedChannel
		result := db.First(&channel, id)
		if result.Error != nil {
			if result.Error == gorm.ErrRecordNotFound {
				c.JSON(http.StatusNotFound, gin.H{"error": "Tracked channel not found"})
			} else {
				c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error"})
			}
			return
		}

		channel.LastScrapedAt = time.Now().Unix()
		result = db.Save(&channel)
		if result.Error != nil {
			c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to update last scraped time"})
			return
		}

		c.JSON(http.StatusOK, channel)
	}
}