import uuid
import json
from datetime import datetime

class AgentCard:
    def __init__(self, name, skills):
        self.name = name
        self.skills = skills

class AgentRegistry:
    def __init__(self):
        self.agents = {}
    def register(self, agent_card):
        self.agents[agent_card.name] = agent_card
    def list_agents(self):
        print("Registered Agents:")
        for name,card in self.agents.items():
            print(f"- {name}: {card.skills}")
    
class message:
    def __init__(self, sender, recipient, content):
        self.sender = sender
        self.recipient = recipient
        self.content = content

class Task:
    def __init__(self, description):
        self.task_id = str(uuid.uuid4())
        self.description = description
        self.status = "submitted"
        self.artifacts = []

    def update_status(self, new_status):
        self.status = new_status
        print(f"Task {self.task_id[:8]} status updated to {self.status}")

class MonitoringAgent:
    def handle(self, task):
        print("\n[Monitoring Agent]")
        metrics = {
            "cpu": "98%",
            "memory": "72%",
            "traffic": "High Traffic Spike"
        }
        return metrics
   
class InfrastructureAgent:
    def handle(self, task):
        print("\n[Infrastructure Agent]")
        health = {
            "server": "Healthy",
            "database": "Healthy",
            "instances": 2
        }
        return health
    
class SecurityAgent:
    def handle(self, task):
        print("\n[Security Agent]")
        security = {
            "threats": "None",
            "ddos": "No",
            "intrusion": "No"
        }
        return security
    
class ResolutionAgent:
    def handle(self, monitoring, infra, security):
        print("\n[Resolution Agent]")
        if monitoring["cpu"] == "98%":
            return {
                "root_cause": "Traffic Spike",
                "resolution": "Scale instances from 2 to 5",
                "status": "Resolved"
            }
        return {
            "root_cause": "Unknown",
            "resolution": "Manual Investigation",
            "status": "Pending"
        }
    
class PlannerAgent:
    def __init__(self):
        self.monitor = MonitoringAgent()
        self.infra = InfrastructureAgent()
        self.security = SecurityAgent()
        self.resolution = ResolutionAgent()
    def execute(self, task):
        task.update_status("working")
        monitor_result = self.monitor.handle(task)
        infra_result = self.infra.handle(task)
        security_result = self.security.handle(task)
        resolution_result = self.resolution.handle(
            monitor_result,
            infra_result,
            security_result
        )
        task.artifacts.extend([
            "metrics.json",
            "infra_report.json",
            "security_report.json"
        ])
        task.update_status("completed")
        report = {
            "incident": task.description,
            "monitoring": monitor_result,
            "infrastructure": infra_result,
            "security": security_result,
            "resolution": resolution_result,
            "artifacts": task.artifacts,
            "generated_at": str(datetime.now())
        }
        return report
    
registry = AgentRegistry()
registry.register(
    AgentCard(
        "MonitoringAgent",
        ["metrics", "cpu", "memory"]
    )
)
 
registry.register(
    AgentCard(
        "InfrastructureAgent",
        ["server", "database"]
    )
)
 
registry.register(
    AgentCard(
        "SecurityAgent",
        ["threat", "attack"]
    )
)
 
registry.register(
    AgentCard(
        "ResolutionAgent",
        ["analysis", "resolution"]
    )
)

registry.list_agents()
print("\n===================================")
print("INCIDENT MANAGEMENT SYSTEM")
print("===================================")
incident = input("\nEnter Incident: ")
task = Task(incident)
planner = PlannerAgent()
final_report = planner.execute(task)
print("\n===================================")
print("FINAL INCIDENT REPORT")
print("===================================")
print(
    json.dumps(
        final_report,
        indent=4
    )
)