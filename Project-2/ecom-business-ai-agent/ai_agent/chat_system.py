"""
Main chat system with GPT-5 integration and function calling capabilities.
Handles conversational AI with business context and tool execution.
"""

from typing import Dict, Any, List, Optional
from pydantic import BaseModel
import json
from openai import OpenAI
from .memory_manager import ConversationMemory
from .sql_executor import SQLExecutor
from .prompts.system_prompt import get_system_prompt

class ChatRequest(BaseModel):
    message: str
    conversation_history: List[Dict[str, Any]] = []

class ChatResponse(BaseModel):
    answer: str
    data: Dict[str, Any] = {}
    tool_calls: List[Dict[str, Any]] = []

class ChatAgent:
    """
    Main conversational AI agent for business analytics.

    Features:
    - GPT-5 integration with function calling
    - Persistent conversation memory
    - Safe SQL execution
    - Business context understanding
    """

    def __init__(self, openai_api_key: str, database_url: str):
        self.client = OpenAI(api_key=openai_api_key)
        self.memory = ConversationMemory(database_url)
        self.sql_executor = SQLExecutor(database_url)

        # Available tools for the AI agent
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "execute_sql",
                    "description": "Execute SQL queries on the sales database. The database has pg_trgm extension enabled with similarity threshold set to 0.25 for fuzzy text matching.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "SQL SELECT query to execute. For fuzzy product searches, use similarity() function."
                            }
                        },
                        "required": ["query"]
                    }
                }
            }
        ]

        # Tool function mapping
        self.tool_functions = {
            "execute_sql": self.sql_executor.execute_sql
        }

    async def chat(self, user_id: str, message: str) -> ChatResponse:
        """
        Process a chat message with conversation context and tool support.

        Args:
            user_id: Unique identifier for the user
            message: User's message/question

        Returns:
            ChatResponse with answer and any tool execution results
        """
        try:
            # Load conversation history
            conversation_history = self.memory.get_conversation_history(user_id, limit=20)

            # Build messages for GPT
            messages = [{"role": "system", "content": get_system_prompt()}]

            # Add conversation history
            messages.extend(conversation_history)

            # Add current user message
            messages.append({"role": "user", "content": message})

            # Call GPT with function calling
            response = self.client.chat.completions.create(
                model="gpt-5",
                messages=messages,
                tools=self.tools,
                tool_choice="auto",
                max_tokens=4000,
                temperature=0.1
            )

            message_response = response.choices[0].message
            tool_calls_data = []

            # Handle tool calls if present
            if message_response.tool_calls:
                for tool_call in message_response.tool_calls:
                    function_name = tool_call.function.name
                    arguments = json.loads(tool_call.function.arguments)

                    print(f"🔧 Executing tool: {function_name} with args: {arguments}")

                    if function_name in self.tool_functions:
                        result = self.tool_functions[function_name](**arguments)
                        tool_calls_data.append({
                            "name": function_name,
                            "arguments": arguments,
                            "result": result
                        })

                        # Add tool result to conversation for final response
                        messages.append({
                            "role": "assistant",
                            "content": None,
                            "tool_calls": [{
                                "id": tool_call.id,
                                "type": "function",
                                "function": {
                                    "name": function_name,
                                    "arguments": tool_call.function.arguments
                                }
                            }]
                        })

                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": json.dumps(result)
                        })

                # Get final response with tool results
                final_response = self.client.chat.completions.create(
                    model="gpt-5",
                    messages=messages,
                    max_tokens=4000,
                    temperature=0.1
                )

                final_answer = final_response.choices[0].message.content
            else:
                final_answer = message_response.content

            # Save conversation exchange
            self.memory.save_conversation_exchange(user_id, message, final_answer)

            return ChatResponse(
                answer=final_answer or "I couldn't generate a response.",
                data={f"{tool['name']}_result": tool["result"] for tool in tool_calls_data} if tool_calls_data else {},
                tool_calls=tool_calls_data
            )

        except Exception as e:
            print(f"❌ Chat processing error: {e}")
            return ChatResponse(
                answer=f"I encountered an error processing your request: {str(e)}",
                data={},
                tool_calls=[]
            )
