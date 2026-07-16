from pydantic import BaseModel
from typing import List

class skill(BaseModel):
    id:str
    description:str
    tags:List[str]

class agent_card(BaseModel):
    name:str
    endpoint:str
    skills:List[skill]

class AgentRegistry:
    def __init__(self):
        self.agents = []
        def register(self, agent):
            self.agents.append(agent)
            def discover(self, tag):
                matches = []
                for agent in self.agents:
                    for skill in agent.skills:
                        if tag in skill.tags:
                            matches.append(agent.name)
                return matches
            
infra = agent_card(
    name="InfrastructureAgent",
    endpoint="http://localhost:8001",
    skills=[
        skill(
            id="docker",
            description="Docker Operations",
            tags=["docker", "container"]
        )
    ]
)
cloud = agent_card(
    name="CloudAgent",
    endpoint="http://localhost:8002",
    skills=[
        skill(
            id="aws",
            description="AWS Operations",
            tags=["aws", "cloud"]
        )
    ]
)
 
registry = AgentRegistry()
registry.register(infra)
registry.register(cloud)
print("\nRegistered Agents")
for agent in registry.agents:
    print("-", agent.name)
print("\nSearching for 'cloud' skill")
result = registry.discover("cloud")
print("Found:", result)