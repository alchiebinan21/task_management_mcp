"""Configuration management for the MCP server"""

import os
from typing import Optional


class Config:
    """Configuration class for MCP server settings"""
    
    def __init__(self):
        self.api_base_url: str = os.getenv(
            "API_BASE_URL", 
            "http://localhost:8000/api/mcp"
        )
        self.api_key: str = os.getenv("MCP_API_KEY", "")
        self.timeout: float = float(os.getenv("API_TIMEOUT", "30.0"))
        # SSL verification: disable for local development (self-signed certs), enable for production
        # Set VERIFY_SSL=false in .env to disable SSL verification
        verify_ssl_env = os.getenv("VERIFY_SSL", "").lower()
        self.verify_ssl: bool = verify_ssl_env not in ("false", "0", "no", "off")
    
    def get_headers(self) -> dict[str, str]:
        """Get HTTP headers with authentication"""
        headers: dict[str, str] = {"Content-Type": "application/json"}
        
        if self.api_key:
            # Support both auth methods
            headers["X-AI-Agent-Api-Key"] = self.api_key
            headers["Authorization"] = f"Bearer {self.api_key}"
        
        return headers
    
    def validate(self) -> tuple[bool, Optional[str]]:
        """Validate configuration"""
        if not self.api_key:
            return False, "MCP_API_KEY environment variable is not set"
        return True, None
