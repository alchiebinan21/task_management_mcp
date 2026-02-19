"""HTTP client for Laravel API communication"""

import httpx
from typing import Any, Optional
from config import Config


class LaravelAPIClient:
    """Client for interacting with Laravel API endpoints"""
    
    def __init__(self, config: Config):
        self.config = config
        self.base_url = config.api_base_url
    
    async def _request(
        self,
        method: str,
        endpoint: str,
        json_data: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        """Make HTTP request to Laravel API"""
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        headers = self.config.get_headers()
        
        async with httpx.AsyncClient(
            timeout=self.config.timeout,
            verify=self.config.verify_ssl
        ) as client:
            response = await client.request(
                method=method,
                url=url,
                headers=headers,
                json=json_data,
            )
            response.raise_for_status()
            return response.json()
    
    async def health_check(self) -> dict[str, Any]:
        """Check API health status"""
        return await self._request("GET", "/health")
    
    async def list_tasks(self) -> list[dict[str, Any]]:
        """Get all tasks"""
        return await self._request("GET", "/tasks")
    
    async def get_task(self, task_id: str) -> dict[str, Any]:
        """Get a specific task by ID"""
        return await self._request("GET", f"/tasks/{task_id}")
    
    async def create_task(
        self,
        title: str,
        description: Optional[str] = None,
        status: Optional[str] = None,
    ) -> dict[str, Any]:
        """Create a new task"""
        payload: dict[str, Any] = {"title": title}
        if description is not None:
            payload["description"] = description
        if status is not None:
            payload["status"] = status
        
        return await self._request("POST", "/tasks", json_data=payload)
    
    async def update_task(
        self,
        task_id: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        status: Optional[str] = None,
    ) -> dict[str, Any]:
        """Update an existing task"""
        payload: dict[str, Any] = {}
        if title is not None:
            payload["title"] = title
        if description is not None:
            payload["description"] = description
        if status is not None:
            payload["status"] = status
        
        # Try PATCH first, fallback to PUT
        try:
            return await self._request("PATCH", f"/tasks/{task_id}", json_data=payload)
        except httpx.HTTPStatusError:
            # Fallback to PUT if PATCH fails
            return await self._request("PUT", f"/tasks/{task_id}", json_data=payload)
    
    async def delete_task(self, task_id: str) -> dict[str, Any]:
        """Delete a task by ID"""
        return await self._request("DELETE", f"/tasks/{task_id}")
