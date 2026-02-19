"""MCP tool definitions and handlers"""

from typing import Any
from mcp.types import Tool
import mcp.types as types
from api_client import LaravelAPIClient
from utils import format_json
import httpx


class TaskTools:
    """Manages MCP tool definitions and handlers for task operations"""
    
    def __init__(self, api_client: LaravelAPIClient):
        self.api_client = api_client
    
    def get_tool_definitions(self) -> list[Tool]:
        """Get all available tool definitions"""
        return [
            Tool(
                name="health_check",
                description="Check the health status of the Laravel API",
                inputSchema={
                    "type": "object",
                    "properties": {},
                },
            ),
            Tool(
                name="list_tasks",
                description="Get a list of all tasks from the Laravel API",
                inputSchema={
                    "type": "object",
                    "properties": {},
                },
            ),
            Tool(
                name="get_task",
                description="Get a specific task by ID",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "type": "string",
                            "description": "The ID of the task to retrieve",
                        }
                    },
                    "required": ["task_id"],
                },
            ),
            Tool(
                name="create_task",
                description="Create a new task",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "title": {
                            "type": "string",
                            "description": "The title of the task",
                        },
                        "description": {
                            "type": "string",
                            "description": "Optional description of the task",
                        },
                        "status": {
                            "type": "string",
                            "description": "Optional status of the task",
                        },
                    },
                    "required": ["title"],
                },
            ),
            Tool(
                name="update_task",
                description="Update an existing task by ID",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "type": "string",
                            "description": "The ID of the task to update",
                        },
                        "title": {
                            "type": "string",
                            "description": "The updated title of the task",
                        },
                        "description": {
                            "type": "string",
                            "description": "The updated description of the task",
                        },
                        "status": {
                            "type": "string",
                            "description": "The updated status of the task",
                        },
                    },
                    "required": ["task_id"],
                },
            ),
            Tool(
                name="delete_task",
                description="Delete a task by ID",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "type": "string",
                            "description": "The ID of the task to delete",
                        }
                    },
                    "required": ["task_id"],
                },
            ),
        ]
    
    async def handle_tool_call(
        self, name: str, arguments: dict[str, Any] | None
    ) -> list[types.TextContent]:
        """Handle tool execution"""
        if arguments is None:
            arguments = {}
        
        try:
            if name == "health_check":
                result = await self.api_client.health_check()
                # Return JSON response that agent can parse
                response_data = {
                    "success": True,
                    "data": result if isinstance(result, dict) else {"status": result}
                }
                return [
                    types.TextContent(
                        type="text",
                        text=format_json(response_data)
                    )
                ]
            
            elif name == "list_tasks":
                tasks = await self.api_client.list_tasks()
                # Return JSON response that agent can parse
                response_data = {
                    "success": True,
                    "data": tasks if isinstance(tasks, list) else tasks.get("data", tasks)
                }
                return [
                    types.TextContent(
                        type="text",
                        text=format_json(response_data)
                    )
                ]
            
            elif name == "get_task":
                task_id = arguments.get("task_id")
                if not task_id:
                    return self._error_response("task_id is required")
                
                task = await self.api_client.get_task(task_id)
                # Return JSON response that agent can parse
                response_data = {
                    "success": True,
                    "data": task if isinstance(task, dict) else {"task": task}
                }
                return [
                    types.TextContent(
                        type="text",
                        text=format_json(response_data)
                    )
                ]
            
            elif name == "create_task":
                title = arguments.get("title")
                if not title:
                    return self._error_response("title is required")
                
                task = await self.api_client.create_task(
                    title=title,
                    description=arguments.get("description"),
                    status=arguments.get("status"),
                )
                # Return JSON response that agent can parse
                response_data = {
                    "success": True,
                    "data": task if isinstance(task, dict) else {"task": task}
                }
                return [
                    types.TextContent(
                        type="text",
                        text=format_json(response_data)
                    )
                ]
            
            elif name == "update_task":
                task_id = arguments.get("task_id")
                if not task_id:
                    return self._error_response("task_id is required")
                
                task = await self.api_client.update_task(
                    task_id=task_id,
                    title=arguments.get("title"),
                    description=arguments.get("description"),
                    status=arguments.get("status"),
                )
                # Return JSON response that agent can parse
                response_data = {
                    "success": True,
                    "data": task if isinstance(task, dict) else {"task": task}
                }
                return [
                    types.TextContent(
                        type="text",
                        text=format_json(response_data)
                    )
                ]
            
            elif name == "delete_task":
                task_id = arguments.get("task_id")
                if not task_id:
                    return self._error_response("task_id is required")
                
                await self.api_client.delete_task(task_id)
                # Return JSON response that agent can parse
                response_data = {
                    "success": True,
                    "message": f"Task {task_id} deleted successfully"
                }
                return [
                    types.TextContent(
                        type="text",
                        text=format_json(response_data)
                    )
                ]
            
            else:
                return self._error_response(f"Unknown tool: {name}")
        
        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP {e.response.status_code}: {e.response.text}"
            return [
                types.TextContent(
                    type="text",
                    text=f"API Error: {error_msg}"
                )
            ]
        except httpx.RequestError as e:
            return [
                types.TextContent(
                    type="text",
                    text=f"Request Error: {str(e)}"
                )
            ]
        except Exception as e:
            return [
                types.TextContent(
                    type="text",
                    text=f"Unexpected error: {str(e)}"
                )
            ]
    
    def _error_response(self, message: str) -> list[types.TextContent]:
        """Create an error response"""
        error_data = {
            "success": False,
            "error": message
        }
        return [
            types.TextContent(
                type="text",
                text=format_json(error_data)
            )
        ]
