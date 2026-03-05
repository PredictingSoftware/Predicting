# BACKUPS

Backup:
`DATABASE_URL=... ./scripts/backup_db.sh`

Restore:
`DATABASE_URL=... ./scripts/restore_db.sh backup.sql`

Cron example:
`0 2 * * * DATABASE_URL=... /path/scripts/backup_db.sh /path/backups/nightly.sql`
