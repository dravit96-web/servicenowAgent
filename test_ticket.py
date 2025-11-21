import os
import requests
from dotenv import load_dotenv

load_dotenv()

# Debug: Print environment variables to verify loading
print("SERVICENOW_URL:", os.getenv('SERVICENOW_URL'))
print("SERVICENOW_USERNAME:", os.getenv('SERVICENOW_USERNAME'))
print("SERVICENOW_PASSWORD:", os.getenv('SERVICENOW_PASSWORD'))  # Be cautious with sensitive data

def create_ticket(short_description: str, description: str, urgency: str) -> dict:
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
        "impact": urgency
    }
    
    try:
        response = requests.post(url, auth=(username, password), headers=headers, json=payload)
        response.raise_for_status()
        result = response.json().get('result', {})
        return {
            "status": "success",
            "ticket_number": result.get('number'),
            "sys_id": result.get('sys_id'),
            "message": "Ticket created successfully."
        }
    except requests.exceptions.RequestException as e:
        return {"status": "error", "error_message": str(e)}

result = create_ticket(
    short_description="Server crash - Urgent",
    description="The main server is down, needs immediate attention.",
    urgency="1"
)
print(result)