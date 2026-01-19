# Custom exceptions
class WorkflowExecutionError(Exception):
    """Raised when workflow execution fails."""
    pass


class AgentError(Exception):
    """Raised when an agent encounters an error."""
    pass


class ConfigurationError(Exception):
    """Raised when there is a configuration error."""
    pass
