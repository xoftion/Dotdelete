DotX Project Overview

DotX is a Flask based X (Twitter) account management platform built for production deployment on Render. The application provides REST APIs for backing up tweets and media, deleting content safely with rate limiting, rebranding profiles, checking monetization status, and maintaining continuous uptime through heartbeat mechanisms.

Project Structure

The application follows a modular architecture with separate managers for different functionalities. The modules directory contains auth_manager for X API authentication, backup_manager for tweet and media backups, delete_manager for safe content deletion with progress tracking, rebrand_manager for profile updates, monetization_checker for account status checks, and logger_config for centralized logging.

The main Flask application is in app.py which sets up all REST endpoints and the background scheduler for keep alive functionality. Deployment files include build.sh for dependency installation, start.sh for launching Gunicorn, and Dockerfile for containerization.

Key Technologies

Python 3.11, Flask 3.0 for the web framework, Tweepy 4.14 for X API integration, Gunicorn for production WSGI server, APScheduler for background tasks, and python-dotenv for environment variable management.

Environment Configuration

The application requires X API credentials stored in environment variables: X_API_KEY, X_API_SECRET, X_ACCESS_TOKEN, X_ACCESS_SECRET, and X_BEARER_TOKEN. The RENDER_EXTERNAL_URL variable is used for heartbeat self pinging.

Current State

All core modules have been implemented with proper error handling and logging. The Flask application includes endpoints for backup, delete, rebrand, monetization checking, rate limit monitoring, and heartbeat status. The deployment infrastructure is ready with Docker configuration and shell scripts.

Recent Changes

Created complete Flask application structure on 2025-10-20. Implemented all core modules including AuthManager, BackupManager, DeleteManager, RebrandManager, and MonetizationChecker. Set up production deployment files with build.sh, start.sh, and Dockerfile. Created comprehensive README with setup and deployment instructions.

Architecture Decisions

Used Tweepy library for official X API v1.1 and v2 access with OAuth 1.0a authentication. Implemented adaptive delay logic with random intervals to mimic human behavior and avoid rate limit violations. Used APScheduler for background heartbeat task to prevent Render deployment from sleeping. Structured code into separate manager modules for maintainability and separation of concerns. Implemented progress tracking for deletion operations with resume capability.
