package models

import (
	"gorm.io/driver/postgres"
	"gorm.io/gorm"
)

type Announcement struct {
	ID        uint   `json:"id" gorm:"primaryKey"`
	Source    string `json:"source"`          // Source of the announcement (Telegram channel, website, etc.)
	RawText   string `json:"raw_text"`        // Original text of the announcement
	Category  string `json:"category"`        // Category extracted from the text
	Price     string `json:"price"`           // Price mentioned in the announcement
	Contacts  string `json:"contacts"`        // Contact information
	Timestamp int64  `json:"timestamp"`       // Unix timestamp of when the announcement was posted
}

func ConnectDB(config *Config) (*gorm.DB, error) {
	dsn := "host=" + config.DBHost + " user=" + config.DBUser + " password=" + config.DBPassword + " dbname=" + config.DBName + " port=" + config.DBPort + " sslmode=disable"
	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{})
	if err != nil {
		return nil, err
	}

	return db, nil
}

func Migrate(db *gorm.DB) {
	db.AutoMigrate(&Announcement{})
}