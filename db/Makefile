SHELL := powershell.exe
include ../.env
export

# Local Database commands
db-status:
	goose -dir migrations postgres "$(DB_URL)" status

db-up:
	goose -dir migrations postgres "$(DB_URL)" up

db-down:
	goose -dir migrations postgres "$(DB_URL)" down

# Supabase Database commands
supa-status:
	goose -dir migrations postgres "$(DB_URL_SUPABASE_SSL)" status

supa-up:
	goose -dir migrations postgres "$(DB_URL_SUPABASE_SSL)" up

# Create a new migration file
db-create:
	goose -dir migrations -s create $(name) sql
