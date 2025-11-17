"""
Todo List MCP Server

A Model Context Protocol (MCP) server implementation for managing todo lists.
This server provides resource interfaces, prompt templates, and tool functions
for creating, reading, updating, and managing todo items for multiple users.

Features:
- User-specific todo list management
- RESTful resource endpoints for configuration and data retrieval
- Prompt templates for user interaction
- CRUD operations for todo items (Create, Read, Update, Delete)
- JSON-based data exchange format

Usage:
    The server can be run directly as a standalone application or integrated
    with MCP-compatible clients for AI-assisted task management.

Architecture:
    - Resources: Provide static or semi-static data (app config, user todos)
    - Prompts: Generate text content and user interactions
    - Tools: Perform operations with parameters and return results

Dependencies:
    - mcp: Model Context Protocol server framework
    - PIL: Image processing (available for future enhancements)
    - Standard library: json, io, datetime
"""

from mcp.server.fastmcp import FastMCP
from PIL import Image as PILImage
import io
import json
from datetime import datetime

# Create an MCP server instance named "Todo Assistant"
mcp = FastMCP("Todo Assistant")

# In-memory database simulation using dictionary structure
# Key: user ID (string), Value: list of todo items for that user
# Each todo item contains: id, title, completed status, and creation timestamp
TODOS = {
    "Tommy": [
        {"id": 1, "title": "Complete project report", "completed": False, "created_at": "2025-03-20"},
        {"id": 2, "title": "Prepare for meeting", "completed": True, "created_at": "2025-03-19"}
    ],
    "Jack": [
        {"id": 1, "title": "Buy birthday gift", "completed": False, "created_at": "2025-03-21"}
    ]
}


@mcp.resource("config://app")
def get_app_config() -> str:
    """
    Resource endpoint for retrieving application configuration.
    
    This resource provides static configuration data about the application
    including name, version, and description. It's accessible via the
    'config://app' URI path.
    
    Returns:
        JSON string containing application metadata:
        - name: Application name
        - version: Semantic version number
        - description: Brief application description
    """
    config = {
        "name": "Todo Assistant",
        "version": "1.0.0",
        "description": "A simple todo list management tool"
    }
    return json.dumps(config, ensure_ascii=False)


@mcp.resource("todos://{user_id}")
def get_user_todos(user_id: str) -> str:
    """
    Resource endpoint for retrieving a specific user's todo list.
    
    Provides read-only access to a user's todo items through the
    'todos://{user_id}' URI path. If the user doesn't exist, returns
    an empty list.
    
    Args:
        user_id: Unique identifier for the user whose todos to retrieve
        
    Returns:
        JSON string containing the user's todo list or empty array if user not found
    """
    if user_id in TODOS:
        return json.dumps(TODOS[user_id], ensure_ascii=False)
    return json.dumps([], ensure_ascii=False)


@mcp.prompt("greeting")
def greeting(name: str) -> str:
    """
    Prompt template for generating personalized user greetings.
    
    This prompt interface creates welcoming messages that can be used
    by AI systems to initiate conversations with users in a friendly manner.
    
    Args:
        name: User's name for personalization
        
    Returns:
        Formatted greeting string incorporating the user's name
    """
    return f"Hello, {name}! I'm your todo assistant. How can I help you today?"


@mcp.tool()
def add_todo(user_id: str, title: str) -> str:
    """
    Tool function for creating a new todo item for a user.
    
    Creates a new todo item with the specified title for the given user.
    Automatically generates an ID and sets the creation timestamp.
    If the user doesn't exist, creates a new todo list for them.
    
    Args:
        user_id: Unique identifier for the user
        title: Descriptive title of the todo item
        
    Returns:
        JSON string representing the newly created todo item with fields:
        - id: Auto-incremented identifier
        - title: Provided title
        - completed: Initialized to False
        - created_at: Current date in YYYY-MM-DD format
    """
    # Check if user exists, if not create an empty todo list for them
    if user_id not in TODOS:
        TODOS[user_id] = []
    
    # Create a new todo item with auto-increment ID and current timestamp
    new_todo = {
        "id": len(TODOS[user_id]) + 1,
        "title": title,
        "completed": False,
        "created_at": datetime.now().strftime("%Y-%m-%d")
    }
    
    # Add the new todo item to the user's todo list
    TODOS[user_id].append(new_todo)
    # Return the newly created todo item as JSON string
    return json.dumps(new_todo, ensure_ascii=False)


@mcp.tool()
def complete_todo(user_id: str, todo_id: int) -> str:
    """
    Tool function for marking a todo item as completed.
    
    Updates the completion status of a specific todo item for a user.
    Returns an error if the user or todo item cannot be found.
    
    Args:
        user_id: Unique identifier for the user
        todo_id: Numeric identifier of the todo item to complete
        
    Returns:
        JSON string of the updated todo item if successful, otherwise
        error object with message indicating the failure reason
    """
    # Verify user exists
    if user_id not in TODOS:
        return json.dumps({"error": "User not found"}, ensure_ascii=False)
    
    # Search for the todo item with matching ID
    for todo in TODOS[user_id]:
        if todo["id"] == todo_id:
            # Update completion status
            todo["completed"] = True
            # Return the updated todo item
            return json.dumps(todo, ensure_ascii=False)
    
    # Return error if todo item not found
    return json.dumps({"error": "Todo item not found"}, ensure_ascii=False)


@mcp.tool()
def list_todos(user_id: str, show_completed: bool = False) -> str:
    """
    Tool function for retrieving a user's todo items with filtering options.
    
    Returns all todo items for a user, with optional filtering to exclude
    completed items. Useful for getting current pending tasks.
    
    Args:
        user_id: Unique identifier for the user
        show_completed: Boolean flag to include completed items (default: False)
        
    Returns:
        JSON string containing filtered list of todo items, or empty array
        if user not found or no matching items
    """
    # Return empty list if user doesn't exist
    if user_id not in TODOS:
        return json.dumps([], ensure_ascii=False)
    
    # Get all todo items for the user
    todos = TODOS[user_id]
    # Filter out completed items if not requested
    if not show_completed:
        todos = [todo for todo in todos if not todo["completed"]]
    
    # Return the filtered todo list as JSON
    return json.dumps(todos, ensure_ascii=False)


if __name__ == "__main__":
    """
    Main entry point for running the MCP server as a standalone application.
    
    When executed directly (not imported as a module), this block starts
    the MCP server which begins listening for incoming requests on the
    configured port.
    """
    # Start the MCP server and begin listening for requests
    mcp.run()