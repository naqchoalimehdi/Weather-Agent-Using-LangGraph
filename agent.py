"""LangGraph agent for weather updates using Groq LLM"""
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_groq import ChatGroq
from tools import get_weather


class State(TypedDict):
    """Agent state containing conversation messages"""
    messages: Annotated[list, add_messages]


def create_weather_agent(groq_api_key: str, model: str = "llama-3.3-70b-versatile"):
    """
    Create a LangGraph weather agent with Groq LLM.
    
    Args:
        groq_api_key: Groq API key
        model: Groq model to use (default: llama-3.3-70b-versatile)
        
    Returns:
        Compiled LangGraph agent
    """
    # Initialize Groq LLM with weather tool
    llm = ChatGroq(
        api_key=groq_api_key,
        model=model,
        temperature=0.7
    )
    
    # Bind the weather tool to the LLM
    tools = [get_weather]
    llm_with_tools = llm.bind_tools(tools)
    
    # Define the agent node
    def chatbot(state: State):
        """Main agent node that processes messages and decides actions"""
        return {"messages": [llm_with_tools.invoke(state["messages"])]}
    
    # Build the graph
    graph_builder = StateGraph(State)
    
    # Add nodes
    graph_builder.add_node("chatbot", chatbot)
    tool_node = ToolNode(tools=tools)
    graph_builder.add_node("tools", tool_node)
    
    # Add edges
    graph_builder.add_edge(START, "chatbot")
    graph_builder.add_conditional_edges(
        "chatbot",
        tools_condition,
    )
    graph_builder.add_edge("tools", "chatbot")
    
    # Compile the graph
    return graph_builder.compile()


def run_agent(agent, user_input: str) -> str:
    """
    Run the agent with user input and return the response.
    
    Args:
        agent: Compiled LangGraph agent
        user_input: User's message
        
    Returns:
        Agent's response as a string
    """
    messages = [{"role": "user", "content": user_input}]
    result = agent.invoke({"messages": messages})
    
    # Extract the final message from the agent
    final_message = result["messages"][-1]
    return final_message.content
