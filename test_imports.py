import sys
print(f"Python version: {sys.version}")
try:
    import langchain_core
    print(f"langchain-core version: {langchain_core.__version__}")
except Exception as e:
    print(f"langchain-core error: {e}")

try:
    import langchain_groq
    print("langchain-groq import success")
except Exception as e:
    print(f"langchain-groq error: {e}")

try:
    from langgraph.prebuilt import ToolNode, tools_condition
    print("langgraph.prebuilt imports success")
except Exception as e:
    print(f"langgraph error: {e}")
