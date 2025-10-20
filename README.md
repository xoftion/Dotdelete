DotX: X Account Management Platform

DotX is a production grade Flask based web application designed to provide comprehensive control over X (formerly Twitter) accounts. The system handles backup operations, content deletion, profile rebranding, monetization checking, and maintains continuous uptime through intelligent heartbeat mechanisms.

The platform uses the official X API through OAuth 1.0a authentication and fully complies with free tier rate limits. All API interactions include adaptive delay logic that mimics human behavior and prevents rate limit violations or account suspension.

Purpose and Capabilities

DotX acts as your personal X account control center with a REST API backend that enables you to connect your X account, trigger backups of tweets and media, delete posts safely with progress tracking, rebrand your profile including name and bio updates, check monetization status, and monitor system health through live status endpoints.

The backup system saves your entire account content before any deletion occurs, including tweets, retweets, replies, bookmarks, and associated media files like images and videos. Everything gets stored in organized folders under the backups directory with timestamps for easy retrieval.

The deletion manager removes tweets, retweets, and replies in batches while respecting API rate limits. It automatically waits between requests to simulate human activity, saves progress continuously so operations can resume if interrupted, and logs every action for full transparency.

The rebrand manager updates your display name, bio, location, and website information through simple API calls. This makes account transitions seamless whether you are shifting brand identity or refreshing your online presence.

The heartbeat system keeps your Render deployment alive by pinging itself every seven minutes. This prevents the app from sleeping due to inactivity and provides a monitoring endpoint that shows uptime, API connection status, and rate limit information.

Setup Instructions

Clone the repository and navigate to the project directory. Copy the environment example file to create your actual environment configuration by running cp .env.example .env and then edit the .env file with your X API credentials.

You need to obtain your API keys from the X Developer Portal at developer.twitter.com. Create a new app in the portal, generate your API keys and tokens, and copy the consumer keys (API key and secret), authentication tokens (access token and secret), and bearer token into your .env file.

For local development, install the dependencies using pip install dash r requirements.txt. Then start the application with python app.py or use Gunicorn with gunicorn dash dash bind 0.0.0.0:5000 dash dash workers 2 app:app.

For Docker deployment, build the image with docker build dash t dotx period and run the container using docker run dash p 5000:5000 dash dash env dash file .env dotx.

Environment Variables

The application requires several environment variables to function properly. X_API_KEY is your X API consumer key, X_API_SECRET is your X API consumer secret, X_ACCESS_TOKEN is your X access token, X_ACCESS_SECRET is your X access token secret, and X_BEARER_TOKEN is your X bearer token for v2 API access. RENDER_EXTERNAL_URL should be set to your Render deployment URL for the heartbeat system to work correctly.

Deploying to Render

Create a new Web Service on Render and connect your Git repository. Set the environment to Docker and configure the environment variables listed above in the Render dashboard under the Environment section. Render will automatically use the Dockerfile to build and deploy your application.

The build process runs build.sh which installs all Python dependencies and creates necessary directories. The start process executes start.sh which launches Flask through Gunicorn with two worker processes. The application automatically binds to 0.0.0.0:5000 and begins the heartbeat scheduler.

API Endpoints

The root endpoint at GET / returns service information and available endpoints. The heartbeat endpoint at GET /heartbeat shows system status, uptime, heartbeat count, and API connection status. The backup endpoint at POST /backup triggers a full account backup with optional media download controlled by the include_media parameter in the request body. The delete endpoint at POST /delete safely removes content and requires confirmation true in the request body along with optional flags for delete_tweets, delete_retweets, and delete_replies. The rebrand endpoint at POST /rebrand updates profile information using display_name, bio, location, and website fields from the request body. The monetization endpoint at GET /monetization checks account monetization status and returns user statistics. The rate limits endpoint at GET /rate-limits returns current API rate limit status and reset times.

Rate Limiting and Adaptive Behavior

DotX continuously monitors your API rate limits and adjusts request frequency automatically. When approaching limits, the system slows down to prevent exhaustion. All operations include random delays between requests to mimic human activity patterns, with different delay ranges for deletion (2 to 5 seconds), profile updates (3 to 6 seconds), and data fetching (1 to 3 seconds).

The system uses Tweepy's built in wait_on_rate_limit feature which automatically pauses when rate limits are reached and resumes when the limit window resets. This ensures your application never gets suspended for excessive API usage.

Logging and Monitoring

Every API action, delay, and error gets recorded in logs/dotx.log with timestamps. The centralized logging system tracks all backup operations, deletion progress, profile updates, API rate limit checks, and system errors. Log files persist across restarts and provide complete audit trails for all account management activities.

The heartbeat endpoint provides real time monitoring of your deployment. It shows how long the system has been running, how many heartbeat pings have occurred, whether the X API is connected, and current rate limit status for key endpoints.

Keep Alive System

DotX includes an automatic keep alive mechanism that prevents your Render deployment from sleeping. A background scheduler pings the heartbeat endpoint every seven minutes, which counts as activity and keeps the web service awake. This ensures continuous uptime even when no external requests are being made.

The scheduler runs in a separate thread and starts automatically when the Flask application launches. If the self ping fails, the system logs a warning but continues running. This design ensures maximum reliability even if network issues occur.

Production Readiness

DotX is built for production deployment with proper error handling, comprehensive logging, progress tracking, automatic retry logic, rate limit compliance, Docker containerization, and Gunicorn worker management. The application handles interruptions gracefully and can resume long running operations like deletion from where they stopped.

All secrets are managed through environment variables and never logged or exposed. The codebase follows security best practices and uses official API libraries to ensure compliance with X platform policies.

Final Notes

DotX provides a complete solution for X account management without requiring manual scripts or command line tools. The REST API gives you full control over your account through simple HTTP requests. Whether you need to back up years of content before a rebrand, safely delete old posts while preserving your data, or monitor your account status programmatically, DotX handles everything with intelligent rate limiting and human like behavior that keeps your account safe.

The system is designed to run continuously on Render with zero manual intervention. Once deployed, it monitors itself and stays alive automatically. All operations are logged and trackable. The modular architecture makes it easy to extend with additional features or customize for specific use cases.
