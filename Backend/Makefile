# Run posting
# posting --collection api_paths/ --env .env
post:
	posting --collection posting_paths/

# Run server
server:
	uv run main.py

# Locate posting files
config_locate:
	posting locate config
theme_locate:
	posting locate themes

# Help command
help:
	@echo "Available commands:"
	@echo "  make post   - Run posting api client"
	@echo "  make config_locate   - Print config file location of posting"
	@echo "  make theme_locate   - Print theme file location of posting"
	@echo "  make server   - Run api server"
