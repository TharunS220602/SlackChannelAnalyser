#!/bin/bash

# Slack Bot Setup Verification Script

echo "🔍 Checking Slack Bot Configuration..."
echo ""

# Check if .env exists
if [ -f .env ]; then
    echo "✅ .env file found"
    
    # Check for required variables
    if grep -q "SLACK_BOT_TOKEN" .env; then
        echo "✅ SLACK_BOT_TOKEN configured"
    else
        echo "❌ SLACK_BOT_TOKEN missing"
    fi
    
    if grep -q "SLACK_SIGNING_SECRET" .env; then
        echo "✅ SLACK_SIGNING_SECRET configured"
    else
        echo "❌ SLACK_SIGNING_SECRET missing"
    fi
    
    if grep -q "OPENAI_API_KEY" .env; then
        echo "✅ OPENAI_API_KEY configured"
    else
        echo "❌ OPENAI_API_KEY missing"
    fi
else
    echo "❌ .env file not found"
    echo "   Run: cp .env.example .env"
fi

echo ""
echo "📡 Next Steps:"
echo "1. Start server: python main.py"
echo "2. Start ngrok: ngrok http 3000"
echo "3. Update Slack URLs with ngrok URL"
echo "4. Test with /summarize command"
