import openai
from typing import List, Dict
from config import config
import os

class OpenAIClient:
    def __init__(self):
        self.client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
    
    def summarize_messages(self, messages: List[Dict], channel_name: str = "channel", time_range: str = "daily") -> str:
        try:
            formatted_messages = self._format_messages_for_analysis(messages)
            
            if not formatted_messages:
                return f"No messages found in {channel_name} for the {time_range} period."
            
            prompt = self._load_prompt_template(formatted_messages, channel_name, time_range)
            
            response = self.client.chat.completions.create(
                model=config.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that summarizes Slack channel conversations. Always use Slack formatting (*bold*, _italic_, • bullets) and avoid markdown headers. Write conversationally as if updating a teammate who missed the chat."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=config.OPENAI_MAX_TOKENS,
                temperature=config.OPENAI_TEMPERATURE
            )
            
            # Handle case where content might be None
            content = response.choices[0].message.content
            if content is None:
                return f"Unable to generate summary for {channel_name}. Please try again."
            
            return content
            
        except Exception as e:
            print(f"Error summarizing messages: {str(e)}")
            return f"Sorry, I encountered an error while summarizing the {channel_name} messages."
    
    def _format_messages_for_analysis(self, messages: List[Dict]) -> str:
        formatted = []
        
        for message in messages:
            if "text" in message and message["text"].strip():
                user = message.get("user", "Unknown")
                text = message["text"]
                timestamp = message.get("ts", "")
                
                if "thread_ts" in message:
                    formatted.append(f"[Thread] {user}: {text}")
                else:
                    formatted.append(f"{user}: {text}")
        
        return "\n".join(formatted)
    
    def _load_prompt_template(self, formatted_messages: str, channel_name: str, time_range: str) -> str:
        try:
            prompt_file_path = os.path.join("prompts", "summarize_prompt.txt")
            with open(prompt_file_path, 'r') as file:
                prompt_template = file.read()
            
            return prompt_template.format(
                channel_name=channel_name,
                time_range=time_range,
                formatted_messages=formatted_messages
            )
        except FileNotFoundError:
            return f"""
Please analyze and summarize the following Slack messages from {channel_name} over the {time_range} period:

{formatted_messages}

Provide a comprehensive summary that includes:
1. Main topics discussed
2. Key decisions made
3. Important announcements or updates
4. Action items mentioned
5. Overall sentiment and activity level

Format the summary in a clear, organized manner using bullet points and sections as appropriate.
Keep it concise but informative, suitable for team members who missed the conversations.
"""
