from pydantic import BaseModel
from typing import List

class skill(BaseModel):
    id:str
    description:str
    tags:List[str]

class AgentCard(BaseModel):
    name:str
    description:str
    version:str
    endpoint:str
    provider:str
    capabilities:List[str]
    skills:List[skill]

infra_agent = AgentCard(
    name="Infrastructure Agent",
    description="handles server, cloud, and deployment operations",
    version="1.0",
    endpoint="http://localhost:8001",
    provider="InfraOps",
    capabilities=["task execution", "monitoring", "artifact generation"],
    skills=[
        skill(
            id="server_health",
            description="Checks server health",
            tags=[
                "server",
                "health",
                "monitoring"
            ]
        ),
        skill(
            id="docker",
            description="Docker container management",
            tags=[
                "docker",
                "container",
                "deployment"
            ]
        ),
        skill(
            id="autoscaling",
            description="Scale infrastructure resources",
            tags=[
                "cloud",
                "scaling",
                "aws"
            ]
        )
    ]
)

print(
    infra_agent.model_dump_json(
        indent=4
    )
)