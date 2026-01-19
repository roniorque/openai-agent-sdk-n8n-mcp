# n8n-MCP API endpoints
from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    N8nChatRequest, 
    N8nChatResponse, 
    N8nToolsResponse,
    N8nToolInfo,
    ErrorResponse
)
from app.services.agents.workflow import run_n8n_chat, ChatInput
from app.services.mcp.mcp_client import get_mcp_client
from app.core.logging import get_logger


router = APIRouter()
logger = get_logger(__name__)


@router.post(
    "/n8n/chat",
    response_model=N8nChatResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Bad Request"},
        500: {"model": ErrorResponse, "description": "Internal Server Error"},
    },
    summary="Chat with n8n Workflow Builder",
    description="Send a message to the n8n workflow builder agent. The agent can help you search nodes, create workflows, manage executions, and more."
)
async def n8n_chat(request: N8nChatRequest) -> N8nChatResponse:
    """
    Chat with the n8n workflow builder agent.
    
    The agent has access to all n8n-MCP tools and can help you:
    - Search and understand n8n nodes
    - Create, update, and manage workflows
    - Execute and test workflows
    - Deploy templates from the n8n template library
    """
    try:
        chat_input = ChatInput(
            message=request.message,
            conversation_id=request.conversation_id
        )
        result = await run_n8n_chat(chat_input)
        
        return N8nChatResponse(
            success=True,
            response=result.response,
            conversation_id=result.conversation_id,
            message="Chat completed successfully"
        )
    except Exception as e:
        logger.error(f"n8n chat error: {e}")
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")


@router.get(
    "/n8n/tools",
    response_model=N8nToolsResponse,
    responses={
        500: {"model": ErrorResponse, "description": "Internal Server Error"},
    },
    summary="List Available n8n-MCP Tools",
    description="Get a list of all available tools from the n8n-MCP server."
)
async def list_n8n_tools() -> N8nToolsResponse:
    """
    List all available n8n-MCP tools.
    
    Returns information about each tool including name and description.
    These tools are available to the n8n workflow builder agent.
    """
    try:
        client = await get_mcp_client()
        tools = client.tools
        
        tool_infos = [
            N8nToolInfo(
                name=tool.get("name", ""),
                description=tool.get("description", "")
            )
            for tool in tools
        ]
        
        return N8nToolsResponse(
            success=True,
            tools=tool_infos,
            count=len(tool_infos)
        )
    except Exception as e:
        logger.error(f"Failed to list tools: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to list tools: {str(e)}")
