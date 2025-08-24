# Discord Key System

## Overview

This is a Discord bot integrated with a Flask web application that manages key generation and validation for Roblox scripts. The system allows Discord users to generate unique keys through bot commands, which can then be validated by Roblox scripts through REST API endpoints. The web interface provides a dashboard for monitoring key statistics and usage.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Architecture

**Flask Web Application**: The core server runs on Flask with SQLAlchemy ORM for database operations. The application uses a modular structure separating routes, models, and business logic into different files.

**Discord Bot Integration**: Built using discord.py library with command-based interactions. The bot runs concurrently with the Flask server using threading, allowing both services to operate simultaneously.

**Database Layer**: Uses SQLAlchemy with support for both SQLite (development) and PostgreSQL (production via DATABASE_URL environment variable). The schema includes two main entities:
- Keys: Stores generated keys with Discord user associations and usage tracking
- KeyUsage: Historical logging of key validation requests

**Key Management System**: Centralized KeyManager class handles key generation using cryptographically secure random strings, collision detection, and lifecycle management.

### Frontend Architecture

**Web Dashboard**: Simple Bootstrap-based interface providing real-time statistics and key monitoring. Uses Feather icons for UI elements and includes JavaScript utilities for clipboard operations and toast notifications.

**Template System**: Jinja2 templating with a base template structure for consistent styling across pages.

### API Design

**REST API Endpoints**: Provides key validation endpoints specifically designed for Roblox script integration, including proper error handling and response formatting.

**Concurrent Processing**: Dual-service architecture running Flask HTTP server and Discord bot simultaneously using threading.

### Security Considerations

**Key Generation**: Uses Python's secrets module for cryptographically secure random key generation with configurable length (default 16 characters).

**Request Tracking**: Logs IP addresses, user agents, and timestamps for all key validation requests for audit purposes.

**Environment Configuration**: Sensitive data like Discord tokens and database URLs are managed through environment variables.

## External Dependencies

### Core Frameworks
- **Flask**: Web framework for HTTP server and API endpoints
- **SQLAlchemy**: Database ORM for data persistence
- **discord.py**: Python library for Discord bot functionality

### Database
- **SQLite**: Default development database
- **PostgreSQL**: Production database (configurable via DATABASE_URL)

### Frontend Libraries
- **Bootstrap 5**: CSS framework with dark theme support
- **Feather Icons**: Icon library for UI elements

### Discord Integration
- **Discord Bot**: Requires bot token and proper server permissions for message content access

### Deployment Infrastructure
- **ProxyFix**: WSGI middleware for handling proxy headers in production deployments
- **Threading**: Python threading for concurrent Flask and Discord bot execution