# MCP Client for n8n-mcp server
import asyncio
from typing import Any
from mcp import ClientSession
from mcp.client.sse import sse_client

from app.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class N8nMCPClient:
    """
    Client for connecting to the n8n-MCP server.
    
    This client uses Server-Sent Events (SSE) to communicate with the
    hosted n8n-mcp service and execute n8n-related tools.
    """
    
    def __init__(self):
        self.settings = get_settings()
        self._session: ClientSession | None = None
        self._read_stream = None
        self._write_stream = None
        self._tools: list[dict] = []
    
    @property
    def mcp_url(self) -> str:
        """Get the MCP server URL with n8n credentials as query params."""
        base_url = self.settings.N8N_MCP_URL
        if self.settings.N8N_API_URL and self.settings.N8N_API_KEY:
            # Add n8n credentials as query parameters for the MCP server
            separator = "&" if "?" in base_url else "?"
            return f"{base_url}{separator}n8nApiUrl={self.settings.N8N_API_URL}&n8nApiKey={self.settings.N8N_API_KEY}"
        return base_url
    
    async def connect(self) -> None:
        """Establish connection to the n8n-MCP server."""
        logger.info(f"Connecting to n8n-MCP server at {self.settings.N8N_MCP_URL}")
        
        try:
            self._read_stream, self._write_stream = await sse_client(self.mcp_url).__aenter__()
            self._session = ClientSession(self._read_stream, self._write_stream)
            await self._session.__aenter__()
            await self._session.initialize()
            
            # Fetch available tools
            tools_response = await self._session.list_tools()
            self._tools = [tool.model_dump() for tool in tools_response.tools]
            
            logger.info(f"Connected! Found {len(self._tools)} tools")
        except Exception as e:
            logger.error(f"Failed to connect to n8n-MCP server: {e}")
            raise
    
    async def disconnect(self) -> None:
        """Close the connection to the MCP server."""
        if self._session:
            await self._session.__aexit__(None, None, None)
            self._session = None
        logger.info("Disconnected from n8n-MCP server")
    
    @property
    def tools(self) -> list[dict]:
        """Get the list of available MCP tools."""
        return self._tools
    
    async def call_tool(self, tool_name: str, arguments: dict[str, Any]) -> Any:
        """
        Execute a tool on the n8n-MCP server.
        
        Args:
            tool_name: Name of the tool to execute
            arguments: Tool arguments as a dictionary
            
        Returns:
            The tool execution result
        """
        if not self._session:
            raise RuntimeError("Not connected to MCP server. Call connect() first.")
        
        logger.info(f"Calling tool: {tool_name}")
        logger.debug(f"Arguments: {arguments}")
        
        try:
            result = await self._session.call_tool(tool_name, arguments)
            logger.info(f"Tool {tool_name} completed successfully")
            return result
        except Exception as e:
            logger.error(f"Tool {tool_name} failed: {e}")
            raise


# Global client instance
_mcp_client: N8nMCPClient | None = None


async def get_mcp_client() -> N8nMCPClient:
    """Get or create the global MCP client instance."""
    global _mcp_client
    if _mcp_client is None:
        _mcp_client = N8nMCPClient()
        await _mcp_client.connect()
    return _mcp_client


async def close_mcp_client() -> None:
    """Close the global MCP client connection."""
    global _mcp_client
    if _mcp_client:
        await _mcp_client.disconnect()
        _mcp_client = None
