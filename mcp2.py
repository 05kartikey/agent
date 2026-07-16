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
@mcp.tool()
def calculate_premium(age: int, policy_type: str) -> str:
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
        return "Invalid policy type"
    
    return f"Estimated Premium for {policy_type} Insurance at age {age}: ${premium}"

@mcp.tool()
def get_customer(customer_id: str):
    customers = {
        "C001": {"name": "Alice", "age": 28, "policy_id": "P1001"},
        "C002": {"name": "Bob", "age": 45, "policy_id": "P1002"},
        "C003": {"name": "Charlie", "age": 35, "policy_id": "P1003"},
    }
    return customers.get(customer_id, "Customer Not Found")

@mcp.resource("policy://all")
def list_all_policies() -> dict:
    return {
        "P1001": "Health Insurance",
        "P1002": "Car Insurance",
        "P1003": "Life Insurance",
    }

@mcp.resource("insurance://faq")
def get_faq():
    return """
Q. Claim approval time?
A. 5-7 business days.
 
Q. Can I modify my policy?
A. Yes, within 15 days.
 
Q. Required documents?
A. ID Proof
Policy Copy
Incident Report
"""
 
@mcp.resource("customer://{customer_id}/summary")
def customer_summary(customer_id: str):
 
    customers = {
        "CUST001":
        "John Doe\nHealth Insurance\nPremium Rs5000",
 
        "CUST002":
        "Jane Smith\nCar Insurance\nPremium Rs3200",
    }
    return customers.get(
        customer_id,
        "Customer Not Found"
    )

if __name__ == "__main__":
 
    print("=" * 50)
    print("Insurance MCP Server")
    print("=" * 50)
    print("\nTOOLS")
    print("1. get_policy(policy_id)")
    print("2. claim_status(claim_id)")
    print("\nRESOURCES")
    print("policy://all")
    print("insurance://faq")
    print("customer://{customer_id}/summary")
    print("\nWaiting for Client...\n")
    mcp.run()