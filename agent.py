import os
import requests
from dotenv import load_dotenv
from google.adk.agents import Agent

# Load environment variables from .env
load_dotenv()

# Custom tool: Function to create a ServiceNow incident
def create_ticket(short_description: str, description: str, urgency: str) -> dict:
    """
    Creates a ticket (incident) in ServiceNow.
    
    Args:
        short_description: Brief summary of the issue.
        description: Detailed description.
        urgency: Urgency level ('1' for High, '2' for Medium, '3' for Low).
    
    Returns:
        Dict with status and ticket details or error.
    """
    url = f"{os.getenv('SERVICENOW_URL')}/api/now/table/incident"
    username = os.getenv('SERVICENOW_USERNAME')
    password = os.getenv('SERVICENOW_PASSWORD')
    
    if not all([url, username, password]):
        return {"status": "error", "error_message": "Missing ServiceNow credentials."}
    
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    payload = {
        "short_description": short_description,
        "description": description,
        "urgency": urgency,
        "impact": urgency  # Often set to match urgency for simplicity; adjust as needed
    }
    
    try:
        response = requests.post(url, auth=(username, password), headers=headers, json=payload)
        response.raise_for_status()  # Raise error for bad status codes
        result = response.json().get('result', {})
        return {
            "status": "success",
            "ticket_number": result.get('number'),
            "sys_id": result.get('sys_id'),
            "message": "Ticket created successfully."
        }
    except requests.exceptions.RequestException as e:
        return {"status": "error", "error_message": str(e)}

# Define the root agent
root_agent = Agent(
    name="servicenow_ticket_agent",
    model="gemini-1.5-flash",  # Or "gemini-1.5-pro" for more advanced reasoning
    description="Agent for creating tickets in ServiceNow based on user requests.",
    instruction="""You are a helpful agent that creates ServiceNow tickets. 
    Analyze the user's request to extract short_description, description, and urgency (1=High, 2=Medium, 3=Low). 
    If urgency is not specified, default to 2. Use the create_ticket tool to create the ticket.
    Respond with the ticket details if successful.""",
    tools=[create_ticket]
)
  