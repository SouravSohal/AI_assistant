from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import tool

@tool
def perform_web_search(query: str) -> str:
    """
    Performs a web search using DuckDuckGo to find recent information.
    """
    try:
        search_tool = DuckDuckGoSearchRun()
        result = search_tool.invoke(query)
        return result
    except Exception as e:
        return f"Error performing web search: {str(e)}"
