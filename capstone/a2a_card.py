from pydantic import BaseModel
from typing import List

class skill(BaseModel):
    id: str
    description: str
    tags: List[str]

class AgentCard(BaseModel):
    name: str
    description: str
    version: str
    endpoint: str
    skills: List[skill]

# self description
# each skill maps 1:1 to on eof the LangGraph specialist nodes inLanggraph_agent.py.
# an external agent only ever sees this card - never the MCP server , the GitHub API, ot the LangGraph code underneath it.

AGENT_CARD = AgentCard(
    name="LangGraph Agent",
    description="Agentic GitHub intelligence assistant backed by a real MCP server.",
    version="1.0.0",
    endpoint="http://localhost:9001/langgraph_agent",
    skills=[
        skill(
            id="repo_info",
            description="Provides general information about a GitHub repository, including stats, search, and contributors.",
            tags=["GitHub", "repository", "information", "stars", "contributors", "search"]
        ),
        skill(
            id="issue_triage",
            description="Handles queries related to open issues in a GitHub repository.",
            tags=["GitHub", "issues", "triage", "bugs"]
        ),
        skill(
            id="release_notes",
            description="Provides information about the latest release or version of a GitHub repository.",
            tags=["GitHub", "release", "version", "changelog"]
        )
    ]
)

class AgentRegistry:
    def __init__(self):
        self.agents : list[AgentCard]=[]
    def register(self, card: AgentCard):
        self.agents.append(card)
    def discover(self, tag: str) -> list[str]:
        return [a.name for a in self.agents for s in a.skills if tag in s.tags]
    

def demo():
    registry = AgentRegistry()
    registry.register(AGENT_CARD)
    print("Registered agents:")
    for a in registry.agents:
        print(f" - {a.name} : {[s.id for s in a.skills]}")

    print("\nan external agent searching for who can triage GitHub issues:")
    results = registry.discover("triage")
    print(f" discover('triage'): {results}")

    print("\nan external agent searching for release notes:")
    results = registry.discover("release")
    print(f" discover('release'): {results}")

    print("\n Full card as published (this is all an external agent ever sees):")
    print(AGENT_CARD.model_dump_json(indent=2))

if __name__ == "__main__":
    demo()