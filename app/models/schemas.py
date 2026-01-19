# Pydantic schemas for API request/response models
from pydantic import BaseModel, Field
from typing import Optional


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
