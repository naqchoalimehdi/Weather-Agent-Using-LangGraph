"""Main entry point for the weather agent"""
import os
from dotenv import load_dotenv
from agent import create_weather_agent, run_agent


def main():
    """Main function to run the weather agent"""
    # Load environment variables
    load_dotenv()
    
    groq_api_key = os.getenv("GROQ_API_KEY")
    
    if not groq_api_key:
        print("Error: GROQ_API_KEY not found in .env file")
        print("Please create a .env file with your Groq API key")
        print("Example: GROQ_API_KEY=your_key_here")
        return
    
    print("🌤️  Weather Agent with LangGraph & Groq")
    print("=" * 50)
    print("Ask me about the weather in any city!")
    print("Type 'quit' or 'exit' to stop\n")
    
    # Create the agent
    try:
        agent = create_weather_agent(groq_api_key)
        print("✅ Agent initialized successfully!\n")
    except Exception as e:
        print(f"❌ Error initializing agent: {e}")
        return
    
    # Interactive loop
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
                
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Goodbye!")
                break
            
            # Run the agent
            print("\n🤖 Agent: ", end="", flush=True)
            response = run_agent(agent, user_input)
            print(response)
            print()
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")


if __name__ == "__main__":
    main()
