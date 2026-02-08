package handlers

import (
	"net/http"
	"strconv"

	"scrapemaster-backend/models"

	"github.com/gin-gonic/gin"
	"gorm.io/gorm"
)

func GetAnnouncements(db *gorm.DB) gin.HandlerFunc {
	return func(c *gin.Context) {
		var announcements []models.Announcement
		page, err := strconv.Atoi(c.Query("page"))
		if err != nil || page < 1 {
			page = 1
		}

		limit, err := strconv.Atoi(c.Query("limit"))
		if err != nil || limit < 1 || limit > 100 {
			limit = 10
		}

		offset := (page - 1) * limit

		result := db.Offset(offset).Limit(limit).Find(&announcements)
		if result.Error != nil {
			c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to retrieve announcements"})
			return
		}

		c.JSON(http.StatusOK, announcements)
	}
}

func GetAnnouncementByID(db *gorm.DB) gin.HandlerFunc {
	return func(c *gin.Context) {
		id, err := strconv.ParseUint(c.Param("id"), 10, 32)
		if err != nil {
			c.JSON(http.StatusBadRequest, gin.H{"error": "Invalid announcement ID"})
			return
		}

		var announcement models.Announcement
		result := db.First(&announcement, id)
		if result.Error != nil {
			if result.Error == gorm.ErrRecordNotFound {
				c.JSON(http.StatusNotFound, gin.H{"error": "Announcement not found"})
			} else {
				c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error"})
			}
			return
		}

		c.JSON(http.StatusOK, announcement)
	}
}

func CreateAnnouncement(db *gorm.DB) gin.HandlerFunc {
	return func(c *gin.Context) {
		var announcement models.Announcement
		if err := c.ShouldBindJSON(&announcement); err != nil {
			c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
			return
		}

		result := db.Create(&announcement)
		if result.Error != nil {
			c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to create announcement"})
			return
		}

		c.JSON(http.StatusCreated, announcement)
	}
}

func UpdateAnnouncement(db *gorm.DB) gin.HandlerFunc {
	return func(c *gin.Context) {
		id, err := strconv.ParseUint(c.Param("id"), 10, 32)
		if err != nil {
			c.JSON(http.StatusBadRequest, gin.H{"error": "Invalid announcement ID"})
			return
		}

		var announcement models.Announcement
		result := db.First(&announcement, id)
		if result.Error != nil {
			if result.Error == gorm.ErrRecordNotFound {
				c.JSON(http.StatusNotFound, gin.H{"error": "Announcement not found"})
			} else {
				c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error"})
			}
			return
		}

		var updateData models.Announcement
		if err := c.ShouldBindJSON(&updateData); err != nil {
			c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
			return
		}

		db.Model(&announcement).Updates(updateData)
		c.JSON(http.StatusOK, announcement)
	}
}

func DeleteAnnouncement(db *gorm.DB) gin.HandlerFunc {
	return func(c *gin.Context) {
		id, err := strconv.ParseUint(c.Param("id"), 10, 32)
		if err != nil {
			c.JSON(http.StatusBadRequest, gin.H{"error": "Invalid announcement ID"})
			return
		}

		var announcement models.Announcement
		result := db.First(&announcement, id)
		if result.Error != nil {
			if result.Error == gorm.ErrRecordNotFound {
				c.JSON(http.StatusNotFound, gin.H{"error": "Announcement not found"})
			} else {
				c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error"})
			}
			return
		}

		db.Delete(&announcement)
		c.JSON(http.StatusOK, gin.H{"message": "Announcement deleted successfully"})
	}
}

func SearchAnnouncements(db *gorm.DB) gin.HandlerFunc {
	return func(c *gin.Context) {
		searchTerm := c.Query("search")

		var announcements []models.Announcement
		query := db.Model(&models.Announcement{})

		if searchTerm != "" {
			query = query.Where("raw_text LIKE ?", "%"+searchTerm+"%")
		}

		result := query.Find(&announcements)
		if result.Error != nil {
			c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to search announcements"})
			return
		}

		c.JSON(http.StatusOK, announcements)
	}
}