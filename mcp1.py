from mcp.server.fastmcp import FastMCP

mcp=FastMCP("insurance server")

@mcp.tool()
def get_policy_details(policy_id: str) -> str:
    """
    get insurance policy type based on policy id
    args:
        policy_id (str): The ID of the policy to retrieve
    returns:
        str: The type of the insurance policy or an error message
    """
    policies = {
    "P1001": "Health Insurance",
    "P1002": "Car Insurance",
    "P1003": "Life Insurance",
}
    return policies.get(policy_id, "Policy Not Found")
@mcp.tool()
def claim_status(claim_id: str) -> str:
    """
    Check insurance claim status.
    Args:
        claim_id: Claim reference number
    Returns:
        Current claim status
    """
    claims = {
        "C101": "Approved",
        "C102": "Under Review",
        "C103": "Rejected",
        "C104": "Pending Documents"
    }
    return claims.get(claim_id, "Claim Not Found")

@mcp.tool()
def calculate_premium(age: int, policy_type: str) -> str:
    """
    Calculate estimated insurance premium.
    Args:
        age: Customer age
        policy_type: Insurance type
    Returns:
        Estimated premium amount
    """
    if policy_type.lower() == "health":
        if age < 30:
            premium = 5000
        elif age < 50:
            premium = 8000
        else:
            premium = 12000
    elif policy_type.lower() == "life":
        if age < 30:
            premium = 7000
        elif age < 50:
            premium = 10000
        else:
            premium = 15000
    else:
        premium = 6000
    return f"Estimated Premium: ₹{premium}"
 
# =============================================================
# STEP 5 — TOOL 4: GET CUSTOMER DETAILS
# =============================================================
 
@mcp.tool()
def get_customer(customer_id: str) -> str:
    """
    Get customer information.
    Args:
        customer_id: Customer ID
    Returns:
        Customer details
    """
    customers = {
        "CUS101": "John | Health Insurance",
        "CUS102": "Mary | Car Insurance",
        "CUS103": "David | Life Insurance"
    }
    return customers.get(customer_id, "Customer Not Found")
 
if __name__ == "__main__":
 
    print("=" * 60)
    print("INSURANCE MCP SERVER STARTED")
    print("=" * 60)
 
    print("\nAvailable Tools:")
    print("1. get_policy(policy_id)")
    print("2. claim_status(claim_id)")
    print("3. calculate_premium(age, policy_type)")
    print("4. get_customer(customer_id)")
    print("\nWaiting for MCP Client Connection...")
    print("Press Ctrl + C to Stop Server\n")
    
    mcp.run()