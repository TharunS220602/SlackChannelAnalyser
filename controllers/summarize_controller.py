from typing import Dict, Any
from integrations.slack import SlackClient
from integrations.openai import OpenAIClient
from utils.handlers import parse_command, get_time_range_text, format_summary_message

class SummarizeController:
    """Controller for handling channel summarization business logic"""
    
    def __init__(self):
        self.slack_client = SlackClient()
        self.openai_client = OpenAIClient()
    
    async def process_summarize_command(
        self, 
        command: str, 
        text: str, 
        channel_id: str, 
        user_id: str
    ) -> Dict[str, Any]:
        """
        Process a summarize command and return the result
        
        Args:
            command: The slash command that was executed
            text: Additional text parameters from the command
            channel_id: The channel where the command was executed
            user_id: The user who executed the command
            
        Returns:
            Dict containing response data with 'success', 'message', and optionally 'error'
        """
        try:
            # Parse the command to get target channel and time range
            command_type, target_channel, hours_back = parse_command(command, text, channel_id)
            
            # Debug logging
            print(f"📍 Debug: Command: {command}, Text: '{text}'")
            print(f"📍 Debug: Channel ID from Slack: {channel_id}")
            print(f"📍 Debug: Target channel after parsing: {target_channel}")
            
            if not target_channel:
                return {
                    "success": False,
                    "message": "Please specify a valid channel.",
                    "response_type": "ephemeral"
                }
            
            # For /summarize-channel command, convert channel name to ID
            if command == "/summarize-channel" and not target_channel.startswith(('C', 'G', 'D')):
                print(f"📍 Debug: Looking up channel ID for name: {target_channel}")
                channel_id_lookup = self.slack_client.find_channel_by_name(target_channel)
                if channel_id_lookup:
                    target_channel = channel_id_lookup
                    print(f"📍 Debug: Found channel ID: {target_channel}")
                else:
                    return {
                        "success": False,
                        "message": f"❌ Channel #{target_channel} not found. Make sure the bot has access to this channel.",
                        "response_type": "ephemeral"
                    }
            
            # Get channel information
            channel_info = self.slack_client.get_channel_info(target_channel)
            channel_name = channel_info.get("name", "Unknown") if channel_info else "Unknown"
            
            # Debug logging
            print(f"📍 Debug: Channel info retrieved: {channel_info is not None}")
            print(f"📍 Debug: Channel name: {channel_name}")
            
            # Fetch messages from the channel
            messages = self.slack_client.read_messages(target_channel, hours_back)
            
            # Debug logging
            print(f"📍 Debug: Messages found: {len(messages)}")
            
            if not messages:
                return {
                    "success": False,
                    "message": f"No messages found in #{channel_name} for the specified time period.",
                    "response_type": "ephemeral"
                }
            
            # Generate summary using OpenAI
            time_range = get_time_range_text(hours_back)
            summary = self.openai_client.summarize_messages(messages, channel_name, time_range)
            
            # Format the final summary message
            summary_message = format_summary_message(summary, channel_name, time_range, len(messages))
            
            # Post the summary to the requesting channel (where command was run)
            # NOT to the target channel being analyzed
            message_ts = self.slack_client.write_message(channel_id, summary_message)
            
            if message_ts:
                return {
                    "success": True,
                    "message": f"✅ Summary posted for #{channel_name}",
                    "response_type": "ephemeral",
                    "channel_name": channel_name,
                    "message_count": len(messages),
                    "time_range": time_range
                }
            else:
                return {
                    "success": False,
                    "message": f"❌ Failed to post summary for #{channel_name}",
                    "response_type": "ephemeral"
                }
                
        except Exception as e:
            print(f"Error in summarize controller: {str(e)}")
            return {
                "success": False,
                "message": "Sorry, I encountered an error while processing your request.",
                "response_type": "ephemeral",
                "error": str(e)
            } 