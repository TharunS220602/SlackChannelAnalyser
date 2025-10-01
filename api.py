from fastapi import FastAPI, Form, HTTPException, Request, BackgroundTasks
from fastapi.responses import JSONResponse
from controllers.summarize_controller import SummarizeController
import asyncio
import aiohttp

app = FastAPI(title="Slack Channel Analyzer", version="1.0.0")

# Global controller instance (will be initialized on first use)
_controller_instance = None

def get_controller() -> SummarizeController:
    """Get or create the controller instance (lazy initialization)"""
    global _controller_instance
    if _controller_instance is None:
        _controller_instance = SummarizeController()
    return _controller_instance

async def process_command_async(
    command: str,
    text: str, 
    channel_id: str,
    user_id: str,
    response_url: str
):
    """Process the command asynchronously and send result to response_url"""
    try:
        controller = get_controller()
        
        # Process the command
        result = await controller.process_summarize_command(
            command=command,
            text=text,
            channel_id=channel_id,
            user_id=user_id
        )
        
        # Send the actual result to Slack via response_url
        async with aiohttp.ClientSession() as session:
            payload = {
                "response_type": "in_channel",
                "text": result["message"] if not result.get("success") else "Summary generated successfully!"
            }
            
            # If successful, the summary was already posted by the controller
            # This is just the confirmation message
            if not result.get("success"):
                async with session.post(response_url, json=payload) as resp:
                    print(f"Sent error response to Slack: {resp.status}")
                    
    except Exception as e:
        print(f"Error in async processing: {str(e)}")
        # Send error message to Slack
        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "response_type": "ephemeral",
                    "text": f"❌ Error processing command: {str(e)}"
                }
                async with session.post(response_url, json=payload) as resp:
                    print(f"Sent error response to Slack: {resp.status}")
        except:
            pass

@app.post("/api/summarize")
async def summarize_endpoint(
    background_tasks: BackgroundTasks,
    command: str = Form(...),
    text: str = Form(""),
    channel_id: str = Form(...),
    user_id: str = Form(...),
    response_url: str = Form(...)
):
    """
    Slack slash command endpoint for channel summarization
    
    This endpoint receives Slack slash commands and processes them asynchronously
    """
    # Add the task to background processing
    background_tasks.add_task(
        process_command_async,
        command,
        text,
        channel_id,
        user_id,
        response_url
    )
    
    # Immediately return acknowledgment to Slack
    return JSONResponse({
        "response_type": "ephemeral",
        "text": "⏳ Processing your request... This may take a few moments."
    })

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy", 
        "service": "slack-channel-analyzer",
        "version": "1.0.0"
    }

@app.get("/")
async def root():
    """Root endpoint with basic API information"""
    return {
        "name": "Slack Channel Analyzer API",
        "version": "1.0.0",
        "endpoints": {
            "summarize": "/api/summarize (POST)",
            "health": "/health (GET)"
        }
    }
