package models

import (
	"time"

	"gorm.io/gorm"
)

type TrackedChannel struct {
	ID             uint   `json:"id" gorm:"primaryKey"`
	ChannelUsername string `json:"channel_username" gorm:"uniqueIndex"`
	LastScrapedAt  int64  `json:"last_scraped_at"`  // Unix timestamp of last scraping
	ScrapingPeriod int    `json:"scraping_period"`  // Period in minutes for scraping
	IsActive       bool   `json:"is_active"`        // Whether the channel is actively being tracked
	CreatedAt      int64  `json:"created_at"`       // Unix timestamp of when the channel was added to tracking
}

// BeforeCreate hook to set CreatedAt timestamp
func (tc *TrackedChannel) BeforeCreate(tx *gorm.DB) error {
	tc.CreatedAt = time.Now().Unix()
	return nil
}

// UpdateLastScraped updates the last scraped timestamp
func (tc *TrackedChannel) UpdateLastScraped(db *gorm.DB) error {
	tc.LastScrapedAt = time.Now().Unix()
	return db.Save(tc).Error
}