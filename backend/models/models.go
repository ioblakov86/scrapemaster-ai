package models

import (
	"time"

	"gorm.io/driver/postgres"
	"gorm.io/gorm"
)

type Announcement struct {
	ID        uint   `json:"id" gorm:"primaryKey"`
	Source    string `json:"source"`          // Source of the announcement (Telegram channel, website, etc.)
	RawText   string `json:"raw_text"`        // Original text of the announcement
	Timestamp int64  `json:"timestamp"`       // Unix timestamp of when the announcement was posted
	CreatedAt int64  `json:"created_at"`      // Unix timestamp of when the announcement was added to our DB
}

func ConnectDB(host, port, user, password, dbname string) (*gorm.DB, error) {
	dsn := "host=" + host + " user=" + user + " password=" + password + " dbname=" + dbname + " port=" + port + " sslmode=disable"
	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{})
	if err != nil {
		return nil, err
	}

	return db, nil
}

func Migrate(db *gorm.DB) {
	// Migrate the models
	db.AutoMigrate(&Announcement{}, &TrackedChannel{})

	// Remove old columns that are no longer needed
	db.Migrator().DropColumn(&Announcement{}, "category")
	db.Migrator().DropColumn(&Announcement{}, "price")
	db.Migrator().DropColumn(&Announcement{}, "contacts")
}

// BeforeCreate hook to set CreatedAt timestamp
func (a *Announcement) BeforeCreate(tx *gorm.DB) error {
	a.CreatedAt = time.Now().Unix()
	return nil
}