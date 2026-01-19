# Workflow execution logic
from pydantic import BaseModel
from agents import TResponseInputItem, Runner, RunConfig, trace

from app.services.agents.email_composer import email_composer, email_composer_2
from app.core.logging import get_logger


logger = get_logger(__name__)


def approval_request(message: str) -> bool:
    """
    Placeholder for approval logic.
    
    TODO: Implement actual approval mechanism (e.g., webhook, queue, etc.)
    
    Args:
        message: The message to approve
        
    Returns:
        True if approved, False otherwise
    """
    # Default to approved for now
    return True


class WorkflowInput(BaseModel):
    """Input model for the workflow."""
    input_as_text: str


async def run_workflow(workflow_input: WorkflowInput) -> dict:
    """
    Execute the email composer workflow.
    
    This workflow runs the email composer agent to generate a re-engagement email.
    If the initial email is not approved, it runs a second agent to revise it.
    
    Args:
        workflow_input: The input containing customer information as text
        
    Returns:
        A dictionary containing the output text
    """
    with trace("Hippocket Email Composer"):
        workflow = workflow_input.model_dump()
        
        logger.info("Starting email composer workflow")
        
        conversation_history: list[TResponseInputItem] = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_text",
                        "text": workflow["input_as_text"]
                    }
                ]
            }
        ]
        
        # Run the primary email composer agent
        logger.info("Running email composer agent")
        email_composer_result_temp = await Runner.run(
            email_composer,
            input=[*conversation_history],
            run_config=RunConfig(
                trace_metadata={
                    "__trace_source__": "agent-builder",
                    "workflow_id": "wf_696d88570de081909acc2424501d38340060b98069678515"
                }
            )
        )
        
        conversation_history.extend([
            item.to_input_item() for item in email_composer_result_temp.new_items
        ])
        
        email_composer_result = {
            "output_text": email_composer_result_temp.final_output_as(str)
        }
        
        logger.info("Email composer completed")
        
        approval_message = ""
        
        if approval_request(approval_message):
            logger.info("Email approved, returning result")
            return email_composer_result
        else:
            # Run the revision agent if not approved
            logger.info("Email not approved, running revision agent")
            email_composer_2_result_temp = await Runner.run(
                email_composer_2,
                input=[*conversation_history],
                run_config=RunConfig(
                    trace_metadata={
                        "__trace_source__": "agent-builder",
                        "workflow_id": "wf_696d88570de081909acc2424501d38340060b98069678515"
                    }
                )
            )
            
            conversation_history.extend([
                item.to_input_item() for item in email_composer_2_result_temp.new_items
            ])
            
            email_composer_2_result = {
                "output_text": email_composer_2_result_temp.final_output_as(str)
            }
            
            logger.info("Revision completed, returning result")
            return email_composer_2_result
