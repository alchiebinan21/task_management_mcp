#!/usr/bin/env python3
"""
MCP Server for Laravel Tasks API
Connects to Laravel API at http://localhost:8000/api/mcp
"""

import asyncio
import os
import sys
from mcp.server import Server
from mcp.server.stdio import stdio_server
from config import Config
from api_client import LaravelAPIClient
from tools import TaskTools


class LaravelTasksMCPServer:
    """MCP Server for Laravel Tasks API"""
    
    def __init__(self):
        self.config = Config()
        self.api_client = LaravelAPIClient(self.config)
        self.tools = TaskTools(self.api_client)
        self.server = Server("laravel-tasks-api")
        self._register_handlers()
    
    def _register_handlers(self):
        """Register MCP server handlers"""
        
        @self.server.list_tools()
        async def list_tools():
            """List all available tools"""
            return self.tools.get_tool_definitions()
        
        @self.server.call_tool()
        async def call_tool(name: str, arguments: dict | None):
            """Handle tool calls"""
            return await self.tools.handle_tool_call(name, arguments)
    
    async def run(self):
        """Run the MCP server"""
        # Validate configuration
        is_valid, error_msg = self.config.validate()
        if not is_valid:
            print(f"Warning: {error_msg}", file=sys.stderr)
        
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options(),
            )


async def main():
    """Main entry point"""
    server = LaravelTasksMCPServer()
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())
