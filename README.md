# Slack Channel Analyzer

A Slack bot that analyzes channel messages and provides AI-powered summaries using OpenAI's GPT-4o model. The bot can fetch messages from any channel (public/private), including threads, and post intelligent summaries.

## Features

- **Message Fetching**: Retrieves messages from public and private channels including threaded conversations
- **AI Summarization**: Uses OpenAI's GPT-4o model to analyze and summarize channel conversations
- **Flexible Time Ranges**: Supports hourly, daily, weekly, monthly, and custom date ranges
- **Multiple Commands**: Different slash commands for various summarization needs
- **Smart Posting**: Posts summaries back to the requesting channel

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Configuration

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Required environment variables:
- `SLACK_BOT_TOKEN`: Your Slack Bot User OAuth Token (starts with `xoxb-`)
- `SLACK_SIGNING_SECRET`: Your Slack app's signing secret
- `OPENAI_API_KEY`: Your OpenAI API key
- `PORT`: Port to run the server (default: 8000)

### 3. Slack App Configuration

1. Create a new Slack app at https://api.slack.com/apps
2. Add the following OAuth scopes under "OAuth & Permissions":
   - `channels:history` - Read messages from public channels
   - `groups:history` - Read messages from private channels
   - `channels:read` - View basic information about public channels
   - `groups:read` - View basic information about private channels
   - `chat:write` - Send messages
   - `commands` - Create slash commands

3. Create slash commands under "Slash Commands":
   - `/summarize` - Request URL: `https://ngrok.com/api/summarize` (for local testing)
   - `/summarize-n` - Request URL: `<YOUR-NGROK-URL>/api/summarize` (for local testing)
   - `/summarize-channel` - Request URL: `<YOUR-NGROK-URL>/api/summarize` (for local testing)
   
   For local development, use [ngrok](https://ngrok.com/) to expose your local server:
   ```bash
   ngrok http 3000
   ```
   
   For production, use your actual domain:
   - `https://your-production-domain.com/api/summarize`

4. Install the app to your workspace and copy the Bot User OAuth Token

### 4. Run the Server

```bash
python main.py
```

The server will start on the configured port (default: 3000).

### 5. Expose Local Server for Slack (Development)

For local development, Slack needs a public URL to send commands to your local server. Use [ngrok](https://ngrok.com/):

```bash
# In a new terminal, expose your local server
ngrok http 3000
```

This will give you a public URL like `https://xxxxx.ngrok.io`. Update your Slack app's slash command URLs to:
- `https://xxxxx.ngrok.io/api/summarize`

## Commands

### `/summarize`
Summarizes the current channel's messages from the last 24 hours.

**Usage:**
```
/summarize
```

### `/summarize-n`
Summarizes the current channel's messages for the specified number of days.

**Usage:**
```
/summarize-n 3
/summarize-n 7
```

### `/summarize-channel`
Summarizes messages from a specific channel. Optionally specify the number of days.

**Usage:**
```
/summarize-channel #general
/summarize-channel #general 2
```

## Architecture

This project follows a clean architecture pattern with clear separation of concerns:

- **`main.py`**: Main entry point to run the server
- **`api.py`**: FastAPI app with HTTP endpoints (clean, no business logic)
- **`controllers/`**: Business logic controllers (MVC pattern)
  - `summarize_controller.py`: Handles channel summarization workflow
- **`config/`**: Configuration and environment setup
  - `config.py`: Environment variables and settings
- **`utils/`**: Utility functions and helpers
  - `handlers.py`: Command parsing and message formatting
- **`integrations/`**: External API integrations
  - `slack.py`: Slack client for reading/writing messages
  - `openai.py`: OpenAI client for message summarization
- **`prompts/`**: Template files for AI prompts
  - `summarize_prompt.txt`: OpenAI summarization prompt template

### Design Principles

- **Separation of Concerns**: API layer only handles HTTP requests/responses
- **Controller Pattern**: Business logic is contained in dedicated controllers
- **Dependency Injection**: Controllers manage their own dependencies
- **Lazy Initialization**: Services are initialized only when needed
- **Error Handling**: Graceful error handling at each layer
- **Modular Design**: Easy to extend with new features and integrations

## Summary Format

The bot generates comprehensive summaries using GPT-4o including:
- Main topics discussed
- Key decisions made
- Important announcements or updates
- Action items mentioned
- Overall sentiment and activity level
- Better context understanding and more detailed analysis

Each summary includes metadata about the channel, time period, and number of messages analyzed.

### AI Model Configuration

The bot uses **GPT-4o** for superior summarization quality with:
- **Model**: `gpt-4o` (configurable in `config/config.py`)
- **Max Tokens**: 1500 (longer, more detailed summaries)
- **Temperature**: 0.7 (balanced creativity and consistency)

## Error Handling

The bot gracefully handles:
- Invalid channel names
- Missing permissions
- API rate limits
- Network issues
- Empty message sets

## URL Configuration

### Development (Local Testing)

When running locally, the server starts on `http://localhost:3000`. To connect with Slack:

1. **Option 1: Use ngrok** (Recommended)
   ```bash
   # Terminal 1: Start your server
   python main.py
   
   # Terminal 2: Expose it with ngrok
   ngrok http 3000
   ```
   Use the ngrok URL (e.g., `https://xxxxx.ngrok.io/api/summarize`) in Slack.

2. **Option 2: Use a reverse proxy service**
   - [localtunnel](https://localtunnel.github.io/www/)
   - [serveo](https://serveo.net/)

### Production Deployment

For production deployment:
- Deploy to a cloud service (AWS, GCP, Azure, Heroku, etc.)
- Use your actual domain: `https://your-app.com/api/summarize`
- Consider using:
  - A proper WSGI server like Gunicorn
  - HTTPS/SSL certificates
  - Proper logging and monitoring
  - Rate limiting
  - Load balancing 