import os
import httpx
from mcp.server.fastmcp import FastMCP

mcp=FastMCP("github intelligence server")

GITHUB_API="https://api.github.com"
GITHUB_TOKEN=os.environ.get("GITHUB_TOKEN")

_HEADERS = {"USER-AGENT": "MCP-Server"}
if GITHUB_TOKEN:
    _HEADERS["Authorization"] = f"Bearer {GITHUB_TOKEN}"

def _get(path: str,params: dict | None = None) ->tuple[int, dict]:
    """    Single shared real HTTP GET against the GitHub REST API."""
    try:
        r=httpx.get(f"{GITHUB_API}{path}",params=params,headers=_HEADERS,timeout=10,follow_redirects=True)
        
        return r.status_code,(r.json() if r.content else {})
    except httpx.RequestError as e:
        return -1, {"message": f"Network error: {e}"}
    
def _friendly_error(status: int, data: dict,context: str) -> str:
    """    Return a friendly error message for a given HTTP status code and response data."""
    if status == 403 and "rate limit" in str(data.get("message","")).lower():
        return (
            f"GitHub API rate limit exceeded. {context}"
            f"unauthenticated requests are limited to 60 per hour. set the GITHUB_TOKEN environment variable to a personal access token to increase the limit to 5000 per hour."
        )
    if status == 404:
        # amazonq-ignore-next-line
        return f"Resource not found. {context} not found on GitHub."
    if status == -1:
        # amazonq-ignore-next-line
        return f"Network error: could not reach GitHub API. {data.get('message')}"
    
    # amazonq-ignore-next-line
    return f"ERROR: GitHub API returned status {status}. {context} {data.get('message','')}"

#TOOLS
@mcp.tool()
def search_repositories(query: str) -> str:
    """
    Search for repositories on GitHub by keyword, topic, or language.
    Args: query (str): The search query string.
    """
    status, data = _get("/search/repositories", params={"q": query,"sort": "stars","per_page": 5})
    if status != 200:
        return _friendly_error(status, data, f"searching for repositories with query '{query}'")
    items = data.get("items", [])
    if not items:
        # amazonq-ignore-next-line
        return f"No repositories found for query '{query}'."
    lines=[f"Top results for '{query}':"]
    for repo in items:
        lines.append(f"- {repo['full_name']}: {repo['description'] or 'No description'} (⭐ {repo['stargazers_count']})")
        lines.append(f"  URL: {repo['html_url']}")
    return "\n".join(lines)

@mcp.tool()
def get_repo_details(owner: str, repo: str) -> str:
    """
    Get details of a specific GitHub repository: stars, forks, open issues, license, and description.
    Args: owner e.g. 'facebook', repo e.g. 'react'
    """
    status, data = _get(f"/repos/{owner}/{repo}")
    if status != 200:
        return _friendly_error(status, data, f"getting details for repository '{owner}/{repo}'")
    license_name = (data.get("license") or {}).get("name", "No license")
    # amazonq-ignore-next-line
    return f"Repository: {data['full_name']}\n | Description: {data['description'] or 'No description'}\n | Stars: {data['stargazers_count']}\n | Forks: {data['forks_count']}\n | Open Issues: {data['open_issues_count']}\n | License: {license_name}"

@mcp.tool()
def list_open_issues(owner: str, repo: str, limit: int = 5) -> str:
    """
    List current open issues for a specific GitHub repository.
    Args : owner ,repo, limit (max issues to return, default 5)
    """
    status, data = _get(f"/repos/{owner}/{repo}/issues", params={"state": "open", "per_page": limit})
    if status != 200:
        return _friendly_error(status, data, f"listing open issues for repository '{owner}/{repo}'")
    if not data:
        # amazonq-ignore-next-line
        return f"No open issues found for repository '{owner}/{repo}'."
    lines=[f"Open issues for '{owner}/{repo}' (showing {len(data)}):"]
    for issue in data:
        labels = ", ".join(l["name"] for l in issue.get("labels", [])) or "No labels"
        lines.append(f"- #{issue['number']} {issue['title']} (by {issue['user']['login']}) [{labels}]")
    return "\n".join(lines)

@mcp.tool()
def list_contributors(owner: str, repo: str, limit: int = 5) -> str:
    """
    List top contributors for a specific GitHub repository by commit count.
    Args: owner, repo, limit (max contributors to return, default 5)
    """
    status, data = _get(f"/repos/{owner}/{repo}/contributors", params={"per_page": limit})
    if status != 200:
        return _friendly_error(status, data, f"listing contributors for repository '{owner}/{repo}'")
    if not data:
        # amazonq-ignore-next-line
        return f"No contributors found for repository '{owner}/{repo}'."
    lines=[f"Top contributors for '{owner}/{repo}' (showing {len(data)}):"]
    for contributor in data:
        lines.append(f"- {contributor['login']} (commits: {contributor['contributions']})")
    return "\n".join(lines)

@mcp.tool()
def get_latest_release(owner: str, repo: str) -> str:
    """
    Get the latest release information for a specific GitHub repository.
    Args: owner, repo
    """
    status, data = _get(f"/repos/{owner}/{repo}/releases/latest")
    if status != 200:
        return _friendly_error(status, data, f"getting latest release for repository '{owner}/{repo}'")
    # amazonq-ignore-next-line
    return f"Latest release for '{owner}/{repo}':\nTag: {data['tag_name']}\nName: {data['name'] or 'No name'}\nPublished at: {data['published_at']}\nURL: {data['html_url']}"

#RESOURCE

@mcp.resource("github://repo/{owner}/{repo}/summary")
def repo_summary_resource(owner: str, repo: str) -> str:
    """
    A pre-formatted, read-only snapshot of a GitHub repository's key stats.
    """
    status, data = _get(f"/repos/{owner}/{repo}")
    if status != 200:
        return _friendly_error(status, data, f"getting details for repository '{owner}/{repo}'")
    # amazonq-ignore-next-line
    return (f"REPO SUMMARY: {data['full_name']}\n | Stars: {data['stargazers_count']}\n | Forks: {data['forks_count']}\n | Open Issues: {data['open_issues_count']}\n | Created At: {data['created_at']} | Last pushed at: {data['pushed_at']}")

#PROMPT

@mcp.prompt()
def issue_triage_prompt() -> str:
    """A structured workflow for triaging GitHub issues"""
    return """
    review this github issue and:
    1. Classify the issue as a bug, feature request, question, documentation, or other.
    2. assign a priority level: critical, high, medium, low based on impact and urgency.
    3. suggest which existing labels it should carry
    4. write a one-sentence summary suitable for a triage dashboard
    Be  concise - output should fit in 4 short lines.
    """

#RUN

if __name__ == "__main__":
    import sys
    print("Starting GitHub Intelligence Server...",file=sys.stderr)
    print("5 tools: search_repositories, get_repo_details, list_open_issues, list_contributors, get_latest_release",file=sys.stderr)
    print("1 resource: github://repo/{owner}/{repo}/summary",file=sys.stderr)
    print("1 prompt: issue_triage_prompt",file=sys.stderr)
    if not GITHUB_TOKEN:
        print("WARNING: GITHUB_TOKEN not set. Unauthenticated requests are limited to 60 per hour.",file=sys.stderr)
    print("Server is ready to accept requests.",file=sys.stderr)
    mcp.run()