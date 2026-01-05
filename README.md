# Weather Agent with LangGraph & Groq

A simple AI agent that provides weather updates using LangGraph and Groq LLM.

## Features

- 🤖 **LangGraph Agent**: Intelligent workflow with state management
- ⚡ **Groq LLM**: Fast inference using Llama 3.3 70B
- 🌍 **No Weather API Key**: Uses Open-Meteo free API
- 💬 **Natural Language**: Conversational weather updates
- 🔧 **Tool Calling**: Automatic weather data retrieval

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file in the project root:

```bash
GROQ_API_KEY=your_groq_api_key_here
```

Get your Groq API key from: https://console.groq.com/keys

### 3. Run the Agent (Web UI)

```bash
streamlit run app.py
```

### 4. Run the Agent (CLI)

```bash
python main.py
```

## Usage

### Web Interface (SkyCast)
1. Open the URL provided by Streamlit (usually http://localhost:8501).
2. Enter your Groq API Key in the sidebar.
3. (Optional) Enter your OpenWeatherMap key for premium data.
4. Click "Initialize Agent".
5. Start chatting!

### CLI Interface
Simply ask about the weather in any city:
...

```
You: What's the weather in London?
🤖 Agent: The weather in London, UK is currently...

You: How's the weather in Tokyo?
🤖 Agent: In Tokyo, Japan, the current weather is...

You: quit
👋 Goodbye!
```

## Architecture

### Components

- **`tools.py`**: Weather tool using Open-Meteo API (no key required)
- **`agent.py`**: LangGraph agent with Groq LLM integration
- **`main.py`**: Interactive CLI application

### How It Works

1. User enters a city name
2. LangGraph agent processes the request
3. Groq LLM decides to call the weather tool
4. Tool geocodes the city and fetches weather data
5. Agent generates a natural language response

### LangGraph Workflow

```
START → chatbot → [tools_condition] → tools → chatbot → END
```

- **chatbot**: Main agent node with Groq LLM
- **tools**: Weather tool execution
- **tools_condition**: Decides when to call tools

## API Information

- **Weather Data**: [Open-Meteo](https://open-meteo.com/) - Free, no API key
- **Geocoding**: [Nominatim](https://nominatim.org/) - Free OpenStreetMap geocoder
- **LLM**: [Groq](https://groq.com/) - Requires free API key

## Models

Default model: `llama-3.3-70b-versatile`

Other available Groq models:
- `llama-3.1-70b-versatile`
- `mixtral-8x7b-32768`
- `gemma2-9b-it`

To change the model, edit `agent.py`:

```python
agent = create_weather_agent(groq_api_key, model="mixtral-8x7b-32768")
```

## Requirements

- Python 3.8+
- Internet connection for API calls
- Groq API key (free tier available)

## License

MIT
