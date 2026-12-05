import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage
import requests


load_dotenv()

if not os.getenv("GROQ_API_KEY"):
    raise ValueError("GROQ_API_KEY not found")


chat = ChatGroq(model="qwen/qwen3.8-27b", temperature=0)



@tool
def get_github_stats(owner: str, repo: str) -> dict:
    """
    Fetch live GitHub repository stars, open issues, primary language, and description.
    """
    url = f"https://api.github.com/repos/{owner}/{repo}"
    response = requests.get(url, timeout  = 10)
    if response.status_code!=200:
        return {"Error": f"Can't fetch github repo. Status Code {response.status_code}"}
    
    data = response.json()
    return {
        "Stars": data.get("stargazers_count"),
        "Open Issues": data.get("open_issues_count"),
        "Languague": data.get("language"),
        "Description": data.get("description"),
    }


@tool
def get_pypi_latest(package_name: str) -> dict:
    """
        Fetch the latest version and summary of a Python package from PyPI.
    """
    url = f"https://pypi.org/pypi/{package_name}/json"
    response = requests.get(url, timeout = 10)
    if response.status_code !=200:
        return {"Error":  "Url Not Fetched"}
    
    data = response.json()
    return {
        "Latest version" : data["info"]["version"],
        "summary": (data["info"].get("summary") or "")[:150]
        
    }

#binding tools
tools = [get_github_stats, get_pypi_latest]
tools_by_name = {t.name : t for t in tools}

llm_with_tools = chat.bind_tools(tools)


def ask_agent(query: str) -> str:
    message = [
        SystemMessage(
            content=(
        "You are a helpful tech assistant. You have ONLY two tools available: "
        "'get_github_stats' and 'get_pypi_latest'. "
        "Always call these exact tool names to fetch live GitHub and PyPI data before answering."
    )

        ),
        HumanMessage(content = query)
    ]

    while True:
        ai_msg = llm_with_tools.invoke(message)
        message.append(ai_msg)

        if not ai_msg.tool_calls:
            return ai_msg.content

        for call in ai_msg.tool_calls:
            tool_name = call['name']
            tool_args = call['args']
            print(f"Tool calling {tool_name} with args {tool_args}")

            selected_tool = tools_by_name[tool_name]
            tool_result = selected_tool.invoke(tool_args)

            message.append(
                ToolMessage(
                    content = str(tool_result), tool_call_id = call['id']
                )
            )



if __name__ == "__main__":
    print("Smart Repo & Package Inspector Ready! ('Enter exit to exit)")
    while True:
        query = input("\nEnter your question: ").strip()
        if query.lower() in ["exit", "quit"]:
            break
        if not query:
            continue

        answer = ask_agent(query)
        print(f"\nAnswer:\n{answer}")





    


