import re
import requests
import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

# Configure Gemini API
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# ServiceNow credentials and instance details
SNOW_INSTANCE = os.getenv("SNOW_INSTANCE")  # e.g., 'yourinstance.service-now.com'
SNOW_USER = os.getenv("SNOW_USER")
SNOW_PASS = os.getenv("SNOW_PASS")

def create_servicenow_ticket(short_description: str, description: str, priority: str) -> dict:
    """
    Creates a ticket in ServiceNow via the Table API.
    
    Args:
        short_description (str): Brief summary of the issue
        description (str): Detailed description of the issue
        priority (str): Priority level (e.g., '1 - Critical', '2 - High', '3 - Moderate', '4 - Low')
    
    Returns:
        dict: Response with status and ticket number or error message
    """
    url = f"https://{SNOW_INSTANCE}/api/now/table/incident"
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    payload = {
        "short_description": short_description,
        "description": description,
        "priority": priority
    }
    
    try:
        response = requests.post(url, auth=(SNOW_USER, SNOW_PASS), headers=headers, json=payload)
        if response.status_code == 201:
            ticket_data = response.json()
            return {
                "status": "success",
                "ticket_number": ticket_data["result"]["number"],
                "sys_id": ticket_data["result"]["sys_id"]
            }
        else:
            return {
                "status": "error",
                "error_message": f"Failed to create ticket: {response.text}"
            }
    except Exception as e:
        return {
            "status": "error",
            "error_message": str(e)
        }

def parse_user_input(user_input: str) -> dict:
    """
    Uses Gemini model to parse user input into ticket fields.
    
    Args:
        user_input (str): User's description of the ticket (e.g., "Create a ticket for server crash, urgent")
    
    Returns:
        dict: Parsed fields (short_description, description, priority) or error
    """
    model = genai.GenerativeModel("gemini-1.5-flash")
    prompt = f"""
    You are an assistant that extracts ticket details from user input for ServiceNow.
    The user input is: "{user_input}"
    
    Extract the following fields:
    - short_description: A brief summary of the issue (max 100 characters)
    - description: A detailed description of the issue
    - priority: One of '1 - Critical', '2 - High', '3 - Moderate', '4 - Low'
    
    If any field is missing or unclear, use reasonable defaults:
    - short_description: "Issue reported by user"
    - description: "User-reported issue, details incomplete"
    - priority: "3 - Moderate"
    
    Return the result as a JSON object.
    """
    
    try:
        response = model.generate_content(prompt)
        # Extract JSON from response (assuming Gemini returns JSON-like text)
        json_match = re.search(r'\{.*\}', response.text, re.DOTALL)
        if json_match:
            import json
            return json.loads(json_match.group(0))
        else:
            return {
                "short_description": "Issue reported by user",
                "description": "User-reported issue, details incomplete",
                "priority": "3 - Moderate"
            }
    except Exception as e:
        print(f"Error parsing input with Gemini: {e}")
        return {
            "short_description": "Issue reported by user",
            "description": "User-reported issue, details incomplete",
            "priority": "3 - Moderate"
        }

def main():
    """
    Main function to run the ticket creation agent.
    """
    print("ServiceNow Ticket Creation Agent")
    print("Enter ticket details (e.g., 'Create a ticket for server crash, urgent')")
    print("Type 'exit' to quit")
    
    while True:
        user_input = input("Your input: ")
        if user_input.lower() == "exit":
            print("Exiting...")
            break
        
        # Parse input using Gemini
        ticket_details = parse_user_input(user_input)
        
        # Create ticket in ServiceNow
        result = create_servicenow_ticket(
            short_description=ticket_details["short_description"],
            description=ticket_details["description"],
            priority=ticket_details["priority"]
        )
        
        # Display result
        if result["status"] == "success":
            print(f"Ticket created successfully! Ticket Number: {result['ticket_number']}, Sys ID: {result['sys_id']}")
        else:
            print(f"Error: {result['error_message']}")

if __name__ == "__main__":
    main()