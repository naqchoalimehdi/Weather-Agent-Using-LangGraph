import streamlit as st
import os
import time
from dotenv import load_dotenv
from agent import create_weather_agent, State
from langchain_core.messages import HumanMessage, AIMessage

# --- CONFIGURATION & PAGE SETUP ---
st.set_page_config(
    page_title="SkyCast | AI Weather Agent",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- STYLING (Premium Look) ---
st.markdown("""
<style>
    /* Main Background & Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&family=Outfit:wght@300;400;600;800&display=swap');
    
    .stApp {
        background: radial-gradient(circle at top right, #1a2a6c, #b21f1f, #fdbb2d);
        background-attachment: fixed;
        color: white;
        font-family: 'Inter', sans-serif;
    }

    /* Glassmorphism Sidebar */
    [data-testid="stSidebar"] {
        background: rgba(255, 255, 255, 0.05) !important;
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }

    /* Weather Card Styling */
    .weather-card {
        background: rgba(255, 255, 255, 0.1) !important;
        backdrop-filter: blur(15px);
        -webkit-backdrop-filter: blur(15px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 20px;
        padding: 25px;
        margin: 15px 0;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        transition: transform 0.3s ease;
    }
    .weather-card:hover {
        transform: translateY(-5px);
        border-color: rgba(255, 255, 255, 0.4);
    }

    /* Chat Messages */
    .stChatMessage {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 15px;
        padding: 10px;
        margin-bottom: 15px;
        border: 1px solid rgba(255, 255, 255, 0.03);
    }
    
    /* Branding */
    .logo-text {
        font-family: 'Outfit', sans-serif;
        font-size: 42px;
        font-weight: 800;
        background: linear-gradient(to right, #fff, #ffd700);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -1px;
    }
    
    .subtitle {
        font-size: 18px;
        color: rgba(255, 255, 255, 0.7);
        margin-bottom: 30px;
    }

    /* Input Styling */
    .stTextInput input {
        background: rgba(255, 255, 255, 0.05) !important;
        color: white !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 12px !important;
        padding: 12px 20px !important;
    }
</style>
""", unsafe_allow_html=True)

# --- APP INITIALIZATION ---
load_dotenv()

# Initialize Session State
if "messages" not in st.session_state:
    st.session_state.messages = []

if "agent" not in st.session_state:
    st.session_state.agent = None

# --- SIDEBAR ---
with st.sidebar:
    st.markdown('<div class="logo-text">SkyCast</div>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Next-Gen Weather Intelligence</p>', unsafe_allow_html=True)
    st.divider()
    
    st.markdown("### 🔑 Configuration")
    groq_key = st.text_input("Groq API Key", value=os.getenv("GROQ_API_KEY", ""), type="password")
    owm_key = st.text_input("OpenWeatherMap Key (Optional)", value=os.getenv("OPENWEATHER_API_KEY", ""), type="password")
    
    if st.button("🚀 Initialize Agent", use_container_width=True):
        if not groq_key:
            st.error("Please provide a Groq API Key.")
        else:
            with st.spinner("Compiling LangGraph workflow..."):
                try:
                    # Update env for the session
                    os.environ["GROQ_API_KEY"] = groq_key
                    if owm_key:
                        os.environ["OPENWEATHER_API_KEY"] = owm_key
                    
                    st.session_state.agent = create_weather_agent(groq_key)
                    st.success("Agent Ready!")
                    time.sleep(1)
                    st.rerun()
                except Exception as e:
                    st.error(f"Init Error: {str(e)}")

    st.divider()
    st.markdown("### 🛠️ Capabilities")
    st.info("• Natural Language City Queries\n• Hybrid API Fallback\n• Real-time Data Visualization\n• LangGraph Orchestration")
    
    if st.button("🗑️ Clear Chat", type="secondary", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# --- MAIN INTERFACE ---
st.markdown("### 💬 Ask SkyCast")

# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat Input
if prompt := st.chat_input("What's the weather like in..."):
    if not st.session_state.agent:
        st.warning("Please initialize the agent in the sidebar first!")
    else:
        # Add human message to history
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Generate Response
        with st.chat_message("assistant"):
            response_placeholder = st.empty()
            status_placeholder = st.empty()
            
            try:
                # Prepare agents state
                history = []
                for msg in st.session_state.messages:
                    if msg["role"] == "user":
                        history.append(HumanMessage(content=msg["content"]))
                    else:
                        history.append(AIMessage(content=msg["content"]))

                with st.spinner("Processing with LangGraph..."):
                    # Process current message
                    result = st.session_state.agent.invoke({"messages": history})
                    final_response = result["messages"][-1].content
                    
                    # Display response
                    response_placeholder.markdown(final_response)
                    st.session_state.messages.append({"role": "assistant", "content": final_response})
                    
            except Exception as e:
                st.error(f"Execution Error: {str(e)}")

# --- FOOTER ---
if not st.session_state.messages:
    st.markdown("""
    <div style="text-align: center; padding: 100px; opacity: 0.5;">
        <h2 style="font-weight: 300;">Ready to check the skies?</h2>
        <p>Type a city name to get started.</p>
    </div>
    """, unsafe_allow_html=True)
