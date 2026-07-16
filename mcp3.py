from mcp.server.fastmcp import FastMCP

mcp=FastMCP("insurance server")

@mcp.tool()
def get_policy_details(policy_id: str) -> str:
    policies = {
    "P1001": "Health Insurance",
    "P1002": "Car Insurance",
    "P1003": "Life Insurance",
}
    return policies.get(policy_id, "Policy Not Found")
@mcp.tool()
def claim_status(claim_id: str) -> str:
    claims = {
        "C101": "Approved",
        "C102": "Under Review",
        "C103": "Rejected",
        "C104": "Pending Documents"
    }
    return claims.get(claim_id, "Claim Not Found")

@mcp.resource("policy://all")
def list_all_policies() -> dict:
    return {
        "P1001": "Health Insurance",
        "P1002": "Car Insurance",
        "P1003": "Life Insurance",
    }
@mcp.prompt()
def claim_review_prompt():
    return """
Review the insurance claim.
Step 1:
Verify claim ID.
Step 2:
Check policy validity.
Step 3:
Look for fraud indicators.
Step 4:
Summarize findings.
Step 5:
Recommend
Approve
Investigate
Reject
"""

@mcp.prompt()
def customer_response_prompt():
    return """
When replying to customers:
• Be polite.
• Use available tools.
• Explain clearly.
• Avoid technical terms.
• Offer further help.
"""
@mcp.prompt()
def renewal_reminder_prompt():
    return """
Renewal Reminder
Mention
Policy ID
Expiry Date
Premium Amount
Penalty
Renewal Instructions
"""
 
if __name__ == "__main__":
    print("=" * 50)
    print("Insurance MCP Server")
    print("=" * 50)
    print("\nTOOLS")
    print("1. get_policy_details()")
    print("2. claim_status()")
    print("\nRESOURCE")
    print("policy://all")
    print("\nPROMPTS")
    print("1. claim_review_prompt")
    print("2. customer_response_prompt")
    print("3. renewal_reminder_prompt")
    print("\nWaiting for Client...")
    mcp.run()