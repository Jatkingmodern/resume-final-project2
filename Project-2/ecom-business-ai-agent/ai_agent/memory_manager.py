"""
Conversation memory management with persistent storage and sliding window context.
Handles user conversation threads and context preservation.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import json

class ConversationMemory:
    """
    Manages conversation history and context for users.

    Features:
    - Persistent storage across sessions
    - Sliding window context (configurable size)
    - User-specific conversation threads
    - Context importance scoring
    """

    def __init__(self, database_url: str, max_context_messages: int = 20):
        self.database_url = database_url
        self.max_context_messages = max_context_messages
        # Initialize your database client here
        # self.db_client = create_client(database_url)

    def get_conversation_history(self, user_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Retrieve conversation history for a user.

        Args:
            user_id: Unique identifier for the user
            limit: Maximum number of messages to retrieve

        Returns:
            List of conversation messages in chronological order
        """
        try:
            # Example implementation - replace with your database logic
            query = """
            SELECT message_type, content, timestamp 
            FROM conversation_history 
            WHERE user_id = %s 
            ORDER BY timestamp DESC 
            LIMIT %s
            """

            # Execute query and format results
            # results = self.db_client.execute(query, (user_id, limit))

            # Format for OpenAI messages
            formatted_messages = []
            # for row in reversed(results):  # Reverse to get chronological order
            #     formatted_messages.append({
            #         "role": row["message_type"],  # "user" or "assistant"
            #         "content": row["content"]
            #     })

            return formatted_messages

        except Exception as e:
            print(f"Error retrieving conversation history: {e}")
            return []

    def save_conversation_exchange(self, user_id: str, user_message: str, ai_response: str):
        """
        Save a complete conversation exchange (user message + AI response).

        Args:
            user_id: Unique identifier for the user
            user_message: The user's message
            ai_response: The AI's response
        """
        try:
            timestamp = datetime.utcnow()

            # Save user message
            self._save_message(user_id, "user", user_message, timestamp)

            # Save AI response
            self._save_message(user_id, "assistant", ai_response, timestamp)

            # Clean up old messages (sliding window)
            self._cleanup_old_messages(user_id)

        except Exception as e:
            print(f"Error saving conversation exchange: {e}")

    def _save_message(self, user_id: str, message_type: str, content: str, timestamp: datetime):
        """Save a single message to the database."""
        try:
            # Example implementation - replace with your database logic
            query = """
            INSERT INTO conversation_history (user_id, message_type, content, timestamp)
            VALUES (%s, %s, %s, %s)
            """

            # self.db_client.execute(query, (user_id, message_type, content, timestamp))
            print(f"💾 Saved {message_type} message for user {user_id}")

        except Exception as e:
            print(f"Error saving message: {e}")

    def _cleanup_old_messages(self, user_id: str):
        """
        Remove old messages beyond the sliding window limit.
        Keeps the most recent max_context_messages for each user.
        """
        try:
            # Keep only the most recent messages
            query = """
            DELETE FROM conversation_history 
            WHERE user_id = %s 
            AND id NOT IN (
                SELECT id FROM conversation_history 
                WHERE user_id = %s 
                ORDER BY timestamp DESC 
                LIMIT %s
            )
            """

            # self.db_client.execute(query, (user_id, user_id, self.max_context_messages))

        except Exception as e:
            print(f"Error cleaning up old messages: {e}")

    def get_conversation_summary(self, user_id: str) -> Dict[str, Any]:
        """
        Get a summary of the user's conversation patterns and preferences.

        Returns:
            Dictionary with conversation statistics and insights
        """
        try:
            # Example analytics queries
            summary = {
                "total_messages": 0,
                "avg_session_length": 0,
                "most_asked_topics": [],
                "preferred_response_style": "detailed",
                "last_active": None
            }

            # Implement your analytics logic here

            return summary

        except Exception as e:
            print(f"Error generating conversation summary: {e}")
            return {}

    def clear_conversation(self, user_id: str):
        """Clear all conversation history for a user."""
        try:
            query = "DELETE FROM conversation_history WHERE user_id = %s"
            # self.db_client.execute(query, (user_id,))
            print(f"🗑️ Cleared conversation history for user {user_id}")

        except Exception as e:
            print(f"Error clearing conversation: {e}")
