package routes

import (
	"scrapemaster-backend/handlers"

	"github.com/gin-gonic/gin"
	"gorm.io/gorm"
)

func SetupRoutes(r *gin.Engine, db *gorm.DB) {
	// Public routes
	public := r.Group("/api/v1")
	{
		public.GET("/announcements", handlers.GetAnnouncements(db))
		public.POST("/announcements", handlers.CreateAnnouncement(db))
		public.GET("/announcements/:id", handlers.GetAnnouncementByID(db))

		// Tracked channels routes
		public.GET("/tracked-channels", handlers.GetTrackedChannels(db))
		public.GET("/tracked-channels/:id", handlers.GetTrackedChannelByID(db))
		public.GET("/tracked-channels/username/:username", handlers.GetTrackedChannelByUsername(db))
		public.POST("/tracked-channels", handlers.CreateTrackedChannel(db))
	}

	// Protected routes (require authentication)
	protected := r.Group("/api/v1")
	// protected.Use(auth.JWTAuth()) // Uncomment when authentication is implemented
	{
		protected.PUT("/announcements/:id", handlers.UpdateAnnouncement(db))
		protected.DELETE("/announcements/:id", handlers.DeleteAnnouncement(db))
		protected.GET("/announcements/search", handlers.SearchAnnouncements(db))

		// Tracked channels routes
		protected.PUT("/tracked-channels/:id", handlers.UpdateTrackedChannel(db))
		protected.DELETE("/tracked-channels/:id", handlers.DeleteTrackedChannel(db))
		protected.PUT("/tracked-channels/:id/last-scraped", handlers.UpdateLastScraped(db))
	}
}