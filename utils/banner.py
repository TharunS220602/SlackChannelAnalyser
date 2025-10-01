import socket
from config import config

def get_host_info():
    """Get the current host information"""
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    return hostname, local_ip

def print_startup_banner():
    """Print a formatted startup banner with all relevant URLs"""
    hostname, local_ip = get_host_info()
    
    banner = f"""
╔══════════════════════════════════════════════════════════════════╗
║              🚀 Slack Channel Analyzer v1.0.0 🚀                 ║
╚══════════════════════════════════════════════════════════════════╝

📡 Server Configuration:
   • Port: {config.PORT}
   • Host: 0.0.0.0 (listening on all interfaces)

🌐 Access URLs:
   • Local:   http://localhost:{config.PORT}
   • Network: http://{local_ip}:{config.PORT}

📋 API Endpoints:
   • POST /api/summarize - Slack command handler
   • GET  /health        - Health check
   • GET  /              - API information

💡 Slack Setup Instructions:
   1. For local testing, use ngrok:
      $ ngrok http {config.PORT}
      
   2. Configure Slack slash commands with:
      <NGROK-URL>/api/summarize

🤖 AI Configuration:
   • Model: {config.OPENAI_MODEL}
   • Max Tokens: {config.OPENAI_MAX_TOKENS}

═══════════════════════════════════════════════════════════════════
    """
    
    print(banner) 