import asyncio
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import OpenAIChatCompletionClient
 
model_client = OpenAIChatCompletionClient(
    model="qwen3:8b",
    base_url="http://localhost:11434/v1",
    api_key="ollama",
    model_info={
        "vision": False,
        "function_calling": False,
        "json_output": False,
        "family": "unknown"
    }
)
console = Console()
async def main():
    console.print(
        Panel.fit(
            "AI LOAN APPROVAL SYSTEM",
            border_style="green"
        )
    )
    customer_name = input("Customer Name      : ")
    loan_amount = input("Loan Amount (Rs)   : ")
    monthly_income = input("Monthly Income (Rs): ")
    table = Table(title="Loan Application")
    table.add_column("Field")
    table.add_column("Value")
    table.add_row("Customer", customer_name)
    table.add_row("Loan Amount", f"Rs {loan_amount}")
    table.add_row("Monthly Income", f"Rs {monthly_income}")
    console.print(table)
    risk_agent = AssistantAgent(
        name="RiskAgent",
        model_client=model_client,
        system_message="""
You are a banking risk analyst.
Analyze the application.
Return:
Risk Level: Low / Medium / High
Reason:
<short explanation>
"""
    )
    credit_agent = AssistantAgent(
        name="CreditScoreAgent",
        model_client=model_client,
        system_message="""
You are a credit score specialist.
 
Generate:
Credit Score: 650-850
Recommendation:
APPROVE
REVIEW
REJECT
Keep answer short.
"""
    )
    console.print(
        Panel.fit(
            "Running Risk Assessment...",
            border_style="yellow"
        )
    )
    risk_response = await risk_agent.run(
        task=f"""
Customer Name: {customer_name}
Loan Amount: Rs {loan_amount}
Monthly Income: Rs {monthly_income}
Analyze the loan risk.
"""
    )
    risk_result = risk_response.messages[-1].content
    console.print(
        Panel(
            risk_result,
            title="Risk Agent",
            border_style="red"
        )
    )
    credit_response = await credit_agent.run(
        task=f"""
Customer Name: {customer_name}
Loan Amount: Rs {loan_amount}
Monthly Income: Rs {monthly_income}
Risk Analysis:
{risk_result}
"""
    )
    credit_result = credit_response.messages[-1].content
    console.print(
        Panel(
            credit_result,
            title="Credit Agent",
            border_style="blue"
        )
    )
    console.print(
        Panel.fit(
            "HUMAN APPROVAL REQUIRED",
            border_style="magenta"
        )
    )
    print("\nRisk Analysis:")
    print(risk_result)
    print("\nCredit Analysis:")
    print(credit_result)
    decision = input(
        f"\nApprove Loan of Rs {loan_amount}? (yes/no): "
    ).strip().lower()
 
    if decision == "yes":
        console.print(
            Panel.fit(
                "LOAN APPROVED",
                border_style="green"
            )
        )
    else:
        console.print(
            Panel.fit(
                "LOAN REJECTED",
                border_style="red"
            )
        )
    console.print(
        Panel.fit(
            "Workflow Completed",
            border_style="cyan"
        )
    )
    await model_client.close()

asyncio.run(main())