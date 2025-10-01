#!/usr/bin/env python3

import uvicorn
from api import app
from config import config
from utils.banner import print_startup_banner

def main():
    """Main entry point for the Slack Channel Analyzer"""
    print_startup_banner()
    
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=config.PORT,
        reload=False,
        log_level="info"
    )

if __name__ == "__main__":
    main()
