# Pydantic schemas for API request/response models
from pydantic import BaseModel, Field
from typing import Optional, Any


class WorkflowRequest(BaseModel):
    """Request model for workflow execution."""
    
    input_as_text: str = Field(
        ...,
        description="Input text containing customer information for email generation",
        examples=[
            "Customer Name: John\nItem Name: Steel Blue Argyle boots\nDate: 1 year ago\nNew Collection URL: https://hippocket.com/new\nLocation: HP Toowoomba"
        ]
    )


class WorkflowResponse(BaseModel):
    """Response model for workflow execution."""
    
    success: bool = Field(..., description="Whether the workflow executed successfully")
    output_text: str = Field(..., description="Generated email content")
    message: str = Field(..., description="Status message")


class HealthResponse(BaseModel):
    """Response model for health check endpoint."""
    
    status: str = Field(..., description="Health status", examples=["healthy"])
    message: str = Field(..., description="Health status message")


class ErrorResponse(BaseModel):
    """Standard error response model."""
    
    detail: str = Field(..., description="Error details")
    error_code: Optional[str] = Field(None, description="Optional error code")


# n8n-MCP Schemas
class N8nChatRequest(BaseModel):
    """Request model for n8n agent chat."""
    
    message: str = Field(
        ...,
        description="User message for the n8n workflow builder agent",
        examples=[
            "List all my workflows",
            "Create a workflow that sends Slack notifications when a new email arrives",
            "Search for nodes that can connect to Google Sheets"
        ]
    )
    conversation_id: Optional[str] = Field(
        None,
        description="Optional conversation ID for context continuity"
    )


class N8nChatResponse(BaseModel):
    """Response model for n8n agent chat."""
    
    success: bool = Field(..., description="Whether the chat completed successfully")
    response: str = Field(..., description="Agent response")
    conversation_id: Optional[str] = Field(None, description="Conversation ID")
    message: str = Field(..., description="Status message")


class N8nToolInfo(BaseModel):
    """Information about an available MCP tool."""
    
    name: str = Field(..., description="Tool name")
    description: str = Field(..., description="Tool description")


class N8nToolsResponse(BaseModel):
    """Response model for listing available n8n-MCP tools."""
    
    success: bool = Field(..., description="Whether the request succeeded")
    tools: list[N8nToolInfo] = Field(..., description="List of available tools")
    count: int = Field(..., description="Number of available tools")
