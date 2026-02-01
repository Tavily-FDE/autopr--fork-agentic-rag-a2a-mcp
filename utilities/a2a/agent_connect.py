import httpx
from a2a.client import A2AClient
from a2a.types import AgentCard, SendMessageRequest, Message, TextPart, Role, MessageSendParams
from a2a.client.helpers import create_text_message_object

class AgentConnector:
    """
    Simple A2A Agent Connector that facilitates communication with other agents
    """
    
    def __init__(self, agent_card: AgentCard):
        """
        Initialize the connector with an agent card
        
        Args:
            agent_card: The AgentCard object containing agent connection details
        """
        self.agent_card = agent_card
    
    async def send_task(self, message: str, session_id: str) -> str:
        """
        Send a task/message to the connected agent
        
        Args:
            message: The message or task to send to the agent
            session_id: Session ID for conversation tracking
            
        Returns:
            Response from the agent
        """
        try:
            async with httpx.AsyncClient(timeout=300.0) as httpx_client:
                client = A2AClient(
                    httpx_client=httpx_client,
                    url=self.agent_card.url.rstrip('/')
                )
                
                # Create a Message object with the text content
                message_obj = create_text_message_object(role=Role.user, content=message)
                
                # Create the SendMessageRequest
                request = SendMessageRequest(
                    id=session_id,
                    params=MessageSendParams(message=message_obj)
                )
                
                # Send the message to the agent
                response = await client.send_message(request=request)
                
                # Extract response message from the Task result
                if hasattr(response, 'result') and response.result:
                    task = response.result
                    # Get the most recent message from the agent
                    if task.status and task.status.message:
                        message = task.status.message
                        if message.parts and len(message.parts) > 0:
                            # Extract text from the first part
                            part = message.parts[0]
                            if hasattr(part, 'root') and hasattr(part.root, 'text'):
                                return part.root.text
                            elif hasattr(part, 'text'):
                                return part.text
                    # Fallback: return task info if no message found
                    return str(task)
                return str(response)
                
        except Exception as e:
            return f"Error communicating with agent: {str(e)}"