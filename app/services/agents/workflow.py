# Workflow execution logic for n8n agent
from pydantic import BaseModel
from agents import Runner, RunConfig, trace

from app.services.agents.email_composer import create_n8n_agent
from app.services.mcp.tool_adapter import get_n8n_mcp_tools
from app.services.mcp.mcp_client import get_mcp_client, close_mcp_client
from app.core.logging import get_logger


logger = get_logger(__name__)


class ChatInput(BaseModel):
    """Input model for chat interactions."""
    message: str
    conversation_id: str | None = None


class ChatOutput(BaseModel):
    """Output model for chat responses."""
    response: str
    conversation_id: str | None = None


async def run_n8n_chat(chat_input: ChatInput) -> ChatOutput:
    """
    Execute the n8n workflow builder agent with a user message.
    
    This workflow runs the n8n agent with all MCP tools available
    to help users build and manage n8n workflows.
    
    Args:
        chat_input: The input containing the user's message
        
    Returns:
        ChatOutput with the agent's response
    """
    with trace("n8n Workflow Builder Chat"):
        logger.info("Starting n8n workflow builder chat")
        
        try:
            # Get MCP tools
            logger.info("Fetching n8n-MCP tools...")
            tools = await get_n8n_mcp_tools()
            logger.info(f"Loaded {len(tools)} MCP tools")
            
            # Create agent with tools
            agent = create_n8n_agent(tools=tools)
            
            # Build conversation input
            conversation_input = [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": chat_input.message
                        }
                    ]
                }
            ]
            
            # Run the agent
            logger.info("Running n8n agent...")
            result = await Runner.run(
                agent,
                input=conversation_input,
                run_config=RunConfig(
                    trace_metadata={
                        "__trace_source__": "n8n-mcp-integration",
                        "conversation_id": chat_input.conversation_id or "default"
                    }
                )
            )
            
            response_text = result.final_output_as(str)
            logger.info("n8n agent completed successfully")
            
            return ChatOutput(
                response=response_text,
                conversation_id=chat_input.conversation_id
            )
            
        except Exception as e:
            logger.error(f"n8n agent error: {e}")
            raise


# Keep backward compatibility with old workflow
class WorkflowInput(BaseModel):
    """Legacy input model - kept for backward compatibility."""
    input_as_text: str


async def run_workflow(workflow_input: WorkflowInput) -> dict:
    """
    Legacy workflow function - now routes to n8n chat.
    
    Args:
        workflow_input: The input containing user message as text
        
    Returns:
        Dictionary with output_text field
    """
    chat_input = ChatInput(message=workflow_input.input_as_text)
    result = await run_n8n_chat(chat_input)
    return {"output_text": result.response}
