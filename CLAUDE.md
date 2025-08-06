# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

### Install dependencies
```bash
poetry install
```

### Run the application
```bash
poetry run radiacode_radmon --radmon-user your_username --radmon-password your_password
```

Additional runtime options:
- `--bluetooth-mac`: Bluetooth MAC address of the RadiaCode device
- `--listen-host`: Host to listen on for web server (default: 0.0.0.0)
- `--listen-port`: Port to listen on for web server (default: 8102)

### Development tools
```bash
# Install development dependencies
poetry install --with dev

# Run linters
poetry run ruff check .
poetry run mypy .

# Format code
poetry run ruff format .
```

## Architecture Overview

The application follows a modular async architecture using aiohttp for web serving and asyncio for concurrent operations:

### Core Components

1. **main.py**: Entry point that initializes the web application and starts background tasks
   - Sets up aiohttp web application
   - Manages lifecycle of background tasks for data collection and uploading

2. **config.py**: Configuration management from command-line arguments
   - Handles all runtime configuration including connection details and server settings

3. **radiacode_manager.py**: Manages RadiaCode device connection and data collection
   - Maintains connection to RadiaCode device (USB or Bluetooth)
   - Continuously collects real-time radiation data in background task
   - Maintains rolling history buffer (max 128 entries)
   - Provides spectrum data access

4. **radmon_uploader.py**: Handles uploading data to Radmon.org
   - Runs background task uploading data every 60 seconds
   - Converts RadiaCode count rate to CPM for Radmon format
   - Uses HTTP GET requests to Radmon API

5. **web_server.py**: Local web server for real-time visualization
   - Serves index.html for web UI
   - Provides REST endpoints for spectrum data
   - WebSocket support for real-time data streaming to connected clients

### Data Flow

1. RadiaCode device → radiacode_manager (continuous data collection)
2. radiacode_manager → radmon_uploader (periodic uploads to Radmon.org)
3. radiacode_manager → web_server → browser clients (real-time visualization)

### Key Dependencies

- **radiacode**: Python library for interfacing with RadiaCode devices
- **aiohttp**: Async web framework for both server and client operations
- **asyncio**: Core async operations and task management

## Important Notes

- The application uses Poetry for dependency management
- No test suite currently exists in the repository
- Web UI is served from index.html (static file)
- All components run as async tasks for concurrent operation
- Data history is kept in memory with a rolling buffer of 128 entries