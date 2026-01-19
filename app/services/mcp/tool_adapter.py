# Tool Adapter - Converts MCP tools to OpenAI Agent SDK function tools
from typing import Any, Callable
from agents import FunctionTool

from app.services.mcp.mcp_client import get_mcp_client
from app.core.logging import get_logger

logger = get_logger(__name__)


def create_mcp_tool_function(tool_name: str, tool_description: str) -> Callable:
    """
    Create a callable function wrapper for an MCP tool.
    
    Args:
        tool_name: Name of the MCP tool
        tool_description: Description of the tool
        
    Returns:
        An async function that calls the MCP tool
    """
    async def tool_function(**kwargs) -> str:
        """Execute the MCP tool with provided arguments."""
        try:
            client = await get_mcp_client()
            result = await client.call_tool(tool_name, kwargs)
            
            # Convert result to string for the agent
            if hasattr(result, 'content'):
                # Handle MCP result format
                content_parts = []
                for content in result.content:
                    if hasattr(content, 'text'):
                        content_parts.append(content.text)
                return "\n".join(content_parts) if content_parts else str(result)
            return str(result)
        except Exception as e:
            logger.error(f"Error executing MCP tool {tool_name}: {e}")
            return f"Error: {str(e)}"
    
    tool_function.__name__ = tool_name
    tool_function.__doc__ = tool_description
    return tool_function


def convert_mcp_schema_to_json_schema(mcp_input_schema: dict) -> dict:
    """
    Convert MCP tool input schema to JSON Schema format for OpenAI.
    
    Args:
        mcp_input_schema: The input schema from MCP tool definition
        
    Returns:
        JSON Schema compatible with OpenAI function calling
    """
    if not mcp_input_schema:
        return {"type": "object", "properties": {}, "required": []}
    
    # MCP schemas are typically already in JSON Schema format
    return mcp_input_schema


async def get_n8n_mcp_tools() -> list[FunctionTool]:
    """
    Fetch available tools from n8n-MCP server and convert to OpenAI Agent SDK tools.
    
    Returns:
        List of FunctionTool objects for use with OpenAI Agent SDK
    """
    try:
        client = await get_mcp_client()
        tools = client.tools
        
        function_tools = []
        for tool in tools:
            name = tool.get("name", "")
            description = tool.get("description", "")
            input_schema = tool.get("inputSchema", {})
            
            # Create the tool function
            tool_func = create_mcp_tool_function(name, description)
            
            # Convert to OpenAI Agent SDK FunctionTool
            json_schema = convert_mcp_schema_to_json_schema(input_schema)
            
            function_tool = FunctionTool(
                name=name,
                description=description,
                params_json_schema=json_schema,
                on_invoke_tool=lambda ctx, args, tn=name: _invoke_tool(tn, args)
            )
            function_tools.append(function_tool)
        
        logger.info(f"Created {len(function_tools)} function tools from MCP")
        return function_tools
        
    except Exception as e:
        logger.error(f"Failed to get MCP tools: {e}")
        return []


async def _invoke_tool(tool_name: str, args: str) -> str:
    """
    Invoke an MCP tool with JSON string arguments.
    
    Args:
        tool_name: Name of the tool
        args: JSON string of arguments
        
    Returns:
        Tool result as string
    """
    import json
    try:
        arguments = json.loads(args) if args else {}
        client = await get_mcp_client()
        result = await client.call_tool(tool_name, arguments)
        
        # Convert result to string
        if hasattr(result, 'content'):
            content_parts = []
            for content in result.content:
                if hasattr(content, 'text'):
                    content_parts.append(content.text)
            return "\n".join(content_parts) if content_parts else str(result)
        return str(result)
    except Exception as e:
        logger.error(f"Error invoking tool {tool_name}: {e}")
        return f"Error: {str(e)}"
