from mcp.server.fastmcp import FastMCP

mcp=FastMCP("insurance mcp server")

CUSTOMER_DB = {
    "C001": {"name": "John", "policy_id": "P1001", "since": "2021", "email": "john@example.com"},
    "C002": {"name": "Priya", "policy_id": "P1002", "since": "2023", "email": "priya@example.com"},
    "C003": {"name": "Ravi", "policy_id": "P1003", "since": "2020", "email": "ravi@example.com"},
}
POLICY_DB = {
    "P1001": {"type": "Health Insurance", "premium": 5000, "active": True, "coverage": 200000},
    "P1002": {"type": "Car Insurance", "premium": 3200, "active": True, "coverage": 100000},
    "P1003": {"type": "Life Insurance", "premium": 7800, "active": False, "coverage": 500000},
}
CLAIM_DB = {
    "CL001": {"customer_id": "C001", "policy_id": "P1001", "status": "Approved", "amount": 25000},
    "CL002": {"customer_id": "C002", "policy_id": "P1002", "status": "Under Review", "amount": 80000},
    "CL003": {"customer_id": "C001", "policy_id": "P1001", "status": "Rejected", "amount": 150000},
    "CL004": {"customer_id": "C003", "policy_id": "P1003", "status": "Submitted", "amount": 35000},
}

@mcp.tool()
def get_customer(customer_id: str) -> str:
    """
    Get full customer profile by customer ID.
    """
    record = CUSTOMER_DB.get(customer_id)
    if not record:
        return f"ERROR: Customer {customer_id} not found."
    return (
        f"Customer {customer_id}: "
        f"Name={record['name']}, "
        f"Policy={record['policy_id']}, "
        f"Member since {record['since']}, "
        f"Email={record['email']}"
    )
 
@mcp.tool()
def get_policy(policy_id: str) -> str:
    """
    Get insurance policy details by policy ID.
    """
    record = POLICY_DB.get(policy_id)
    if not record:
        return f"ERROR: Policy {policy_id} not found."
    status = "Active" if record["active"] else "Inactive"
    return (
        f"Policy {policy_id}: "
        f"Type={record['type']}, "
        f"Status={status}, "
        f"Annual Premium=Rs {record['premium']:,}, "
        f"Coverage=Rs {record['coverage']:,}"
    )

@mcp.tool()
def get_claim_status(claim_id: str) -> str:
    """
    Get current claim status.
    """
    record = CLAIM_DB.get(claim_id)
    if not record:
        return f"ERROR: Claim {claim_id} not found."
    return (
        f"Claim {claim_id}: "
        f"Status={record['status']}, "
        f"Amount=Rs {record['amount']:,}, "
        f"Customer={record['customer_id']}, "
        f"Policy={record['policy_id']}"
    )
 
@mcp.tool()
def get_premium_due(customer_id: str) -> str:
    """
    Get premium due.
    """
    customer = CUSTOMER_DB.get(customer_id)
    if not customer:
        return f"ERROR: Customer {customer_id} not found."
    policy = POLICY_DB.get(customer["policy_id"])
    if not policy:
        return f"ERROR: Policy not found."
    return (
        f"Premium due for {customer_id} ({customer['name']}): "
        f"Rs {policy['premium']:,} per year "
        f"for {policy['type']}"
    )
 
@mcp.tool()
def run_frud_check(claim_id: str) -> str:
    """
    Perform fraud analysis.
    """
    claim = CLAIM_DB.get(claim_id)
    if not claim:
        return f"ERROR: Claim {claim_id} not found."
    amount = claim["amount"]
    if amount > 100000:
        risk = "HIGH RISK"
        score = 85
        action = "Manual review required"
    elif amount > 50000:
        risk = "MEDIUM RISK"
        score = 55
        action = "Standard verification"
    else:
        risk = "LOW RISK"
        score = 15
        action = "Proceed normally"
    return (
        f"Fraud Check:\n"
        f"Claim : {claim_id}\n"
        f"Risk  : {risk}\n"
        f"Score : {score}/100\n"
        f"Amount: Rs {amount:,}\n"
        f"Action: {action}"
    )

@mcp.tool()
def renew_policy(policy_id: str) -> str:
    """
    Renew inactive policy.
    """
    policy = POLICY_DB.get(policy_id)
    if not policy:
        return f"ERROR: Policy {policy_id} not found."
    if policy["active"]:
        return f"Policy {policy_id} is already active."
    policy["active"] = True
    return (
        f"Policy {policy_id} renewed successfully.\n"
        f"Type      : {policy['type']}\n"
        f"Premium   : Rs {policy['premium']:,}\n"
        f"Coverage  : Rs {policy['coverage']:,}"
    )
 
if __name__ == "__main__":
    print("=" * 60)
    print("Insurance MCP Server")
    print("=" * 60)
    print("\nAvailable Tools\n")
    print("1. get_customer(customer_id)")
    print("2. get_policy(policy_id)")
    print("3. get_claim_status(claim_id)")
    print("4. get_premium_due(customer_id)")
    print("5. run_fraud_check(claim_id)")
    print("6. renew_policy(policy_id)")
    print("\nWaiting for MCP Client...\n")
    try:
        mcp.run()
    except KeyboardInterrupt:
        print("\nServer stopped.")