"""Utility functions for the MCP server"""

import json
from typing import Any


def format_json(data: Any) -> str:
    """Format JSON data for readable output"""
    return json.dumps(data, indent=2)
