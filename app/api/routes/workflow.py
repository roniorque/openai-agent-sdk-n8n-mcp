# Workflow API endpoints
from fastapi import APIRouter, HTTPException
from app.models.schemas import WorkflowRequest, WorkflowResponse, ErrorResponse
from app.services.agents.workflow import run_workflow, WorkflowInput
from app.core.exceptions import WorkflowExecutionError


router = APIRouter()


@router.post(
    "/workflow/run",
    response_model=WorkflowResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Bad Request"},
        500: {"model": ErrorResponse, "description": "Internal Server Error"},
    },
)
async def execute_workflow(request: WorkflowRequest) -> WorkflowResponse:
    """
    Execute the email composer workflow.
    
    This endpoint runs the email composer agent workflow with the provided input.
    The input should contain customer information formatted as text with the following fields:
    - Customer Name
    - Item Name (past purchase)
    - Date or Time since purchase
    - New Collection URL
    - Location (sender location)
    
    Example input:
    ```
    Customer Name: John
    Item Name: Steel Blue Argyle boots
    Date: 1 year ago
    New Collection URL: https://hippocket.com/new
    Location: HP Toowoomba
    ```
    """
    try:
        workflow_input = WorkflowInput(input_as_text=request.input_as_text)
        result = await run_workflow(workflow_input)
        
        return WorkflowResponse(
            success=True,
            output_text=result.get("output_text", ""),
            message="Workflow executed successfully"
        )
    except WorkflowExecutionError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Workflow execution failed: {str(e)}")
