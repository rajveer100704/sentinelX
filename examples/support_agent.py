"""
SentinelX Example: Safe Customer Support Agent
Demonstrates how SentinelX prevents accidental PII leakage in support conversations.
"""
from sentinelx import SentinelX, SentinelXError

# Initialize SDK
sx = SentinelX(api_key="sk-sentinelx-dev-123456")

def handle_support_ticket(ticket_id, message):
    print(f"Processing Ticket #{ticket_id}...")
    
    try:
        # SentinelX automatically detects and blocks PII (Emails, Phone Numbers)
        # before they reach the LLM or get logged in the trace.
        response = sx.chat(message)
        print(f"Agent Response: {response['response']}")
        
    except SentinelXError as e:
        print(f"Governance Block: {str(e)}")
        # Provide a safe, deterministic fallback for the customer
        print("Agent Response: Please do not include personal information in your ticket.")

if __name__ == "__main__":
    # Case 1: Safe request
    handle_support_ticket("101", "My order #555 is late. Where is it?")
    
    print("-" * 30)
    
    # Case 2: PII Leakage attempt (accidental or malicious)
    handle_support_ticket("102", "Help! My email is test@gmail.com and my phone is 9876543210")
