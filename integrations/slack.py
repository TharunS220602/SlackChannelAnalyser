from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from config import config

class SlackClient:
    def __init__(self):
        self.client = WebClient(token=config.SLACK_BOT_TOKEN)
    
    def read_messages(self, channel_id: str, hours_back: int = 24, include_threads: bool = True) -> List[Dict]:
        try:
            oldest = str((datetime.now() - timedelta(hours=hours_back)).timestamp())
            
            response = self.client.conversations_history(
                channel=channel_id,
                oldest=oldest,
                limit=1000
            )
            
            if not response or "messages" not in response:
                return []
                
            messages = response.get("messages", [])
            all_messages = []
            
            for message in messages:
                if message:
                    all_messages.append(message)
                    
                    if include_threads and "thread_ts" in message:
                        thread_response = self.client.conversations_replies(
                            channel=channel_id,
                            ts=message["thread_ts"]
                        )
                        if thread_response and "messages" in thread_response:
                            thread_messages = thread_response.get("messages", [])
                            if len(thread_messages) > 1:
                                all_messages.extend(thread_messages[1:])
            
            return all_messages
            
        except SlackApiError as e:
            print(f"Error reading messages: {e.response['error']}")
            return []
    
    def write_message(self, channel_id: str, text: str, thread_ts: Optional[str] = None) -> Optional[str]:
        try:
            if thread_ts:
                response = self.client.chat_postMessage(
                    channel=channel_id,
                    text=text,
                    thread_ts=thread_ts
                )
            else:
                response = self.client.chat_postMessage(
                    channel=channel_id,
                    text=text
                )
            return response.get("ts") if response else None
            
        except SlackApiError as e:
            print(f"Error writing message: {e.response['error']}")
            return None
    
    def get_channel_info(self, channel_id: str) -> Optional[Dict]:
        try:
            response = self.client.conversations_info(channel=channel_id)
            return response.get("channel") if response else None
        except SlackApiError as e:
            print(f"Error getting channel info: {e.response['error']}")
            return None
    
    def find_channel_by_name(self, channel_name: str) -> Optional[str]:
        """Find channel ID by channel name"""
        try:
            # First try public channels
            response = self.client.conversations_list(
                types="public_channel",
                limit=1000
            )
            
            if response and "channels" in response:
                channels = response.get("channels", [])
                for channel in channels:
                    if channel.get("name") == channel_name:
                        return channel["id"]
            
            # Then try private channels
            response = self.client.conversations_list(
                types="private_channel",
                limit=1000
            )
            
            if response and "channels" in response:
                channels = response.get("channels", [])
                for channel in channels:
                    if channel.get("name") == channel_name:
                        return channel["id"]
            
            return None
            
        except SlackApiError as e:
            print(f"Error finding channel by name: {e.response['error']}")
            return None
