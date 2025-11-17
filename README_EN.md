[中文](./README.md)

# Todo List MCP Server

A Model Context Protocol (MCP) based todo management server supporting multi-users, CRUD operations, REST-style resource access and AI-friendly prompts. Can run as a standalone service or embed into any MCP-compatible client to equip AI assistants with task management capabilities.

------

## Feature Highlights

| Category                    | Capabilities                                                 |
| :-------------------------- | :----------------------------------------------------------- |
| **User Isolation**          | Each user owns an independent todo list, data is partitioned by user ID |
| **Resource Interface**      | Exposes read-only data via `config://app` and `todos://{user_id}` |
| **Prompt Template**         | Built-in `greeting` prompt for AI to generate personalized welcome messages |
| **Tool Functions**          | Provides three atomic operations: `add_todo` / `complete_todo` / `list_todos` |
| **Data Format**             | Pure JSON interaction, timestamps uniformly formatted as `YYYY-MM-DD` |
| **Zero-dependency Runtime** | Only relies on `fastmcp` and Python standard library, PIL is optional reserved |

------

## Get Started in One Minute

### 1. Installation

```bash
# Create virtual environment (optional)
python -m venv venv && source venv/bin/activate

# Install dependencies
pip install mcp pillow
```

### 2. Start Server

```bash
python todo_server.py
```

By default listens in `stdio` mode, supports connection from any MCP client.

### 3. Quick Experience (Python interactive example)

```python
from todo_server import add_todo, list_todos, complete_todo

# Add a task for Alice
add_todo("Alice", "Write README")

# View Alice's unfinished items
print(list_todos("Alice"))          # [{"id":1,"title":"Write README", ...}]

# Mark as completed
complete_todo("Alice", 1)

# Check again
print(list_todos("Alice"))          # []
```

------

## API Quick Reference

### Resources (Read-only)

| URI                 | Description                      | Example Return                                  |
| :------------------ | :------------------------------- | :---------------------------------------------- |
| `config://app`      | Application metadata             | `{"name":"Todo Assistant","version":"1.0.0"}`   |
| `todos://{user_id}` | Get all todos for specified user | `{"id":1,"title":"...","completed":false, ...}` |

### Prompt Templates

| Name       | Parameters  | Example Output                                               |
| :--------- | :---------- | :----------------------------------------------------------- |
| `greeting` | `name: str` | `"Hello, Alice! I'm your todo assistant. How can I help you today?"` |

### Tools (Writable)

| Function        | Parameters                      | Return Value                           |
| :-------------- | :------------------------------ | :------------------------------------- |
| `add_todo`      | `user_id, title`                | Newly created todo JSON                |
| `complete_todo` | `user_id, todo_id`              | Updated todo JSON or `{"error":"..."}` |
| `list_todos`    | `user_id, show_completed=False` | Filtered todo list JSON                |

------

## Data Model

```json
{
  "id": 1,                        // Auto-increment integer
  "title": "Buy milk",            // Task description
  "completed": false,             // Completion status
  "created_at": "2025-03-21"      // Creation date
}
```

All data is held in memory (`TODOS` dict), lost on service restart, suitable for demo and development. Replace with database persistence for production.