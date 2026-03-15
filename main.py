import os
import sys

# Import our custom modules
from audio.stt import AudioProcessor
from audio.tts import speak
from tools.linux_helper import execute_linux_command
from tools.web_search import perform_web_search
from tools.developer_helper import read_file, write_file
from tools.desktop_helper import open_application

# LangChain components for LLM interactions and Agent execution
from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver

def initialize_agent(model_name="llama3.1"):
    """
    Initializes the local Ollama connection and sets up the Agent with its Tools.
    """
    print(f"[INFO] Initializing Core Agent Engine with model: {model_name}")
    try:
        llm = ChatOllama(model=model_name, temperature=0.3)
        
        # We give the LLM explicit access to these functions
        tools = [
            execute_linux_command, 
            perform_web_search, 
            read_file, 
            write_file,
            open_application
        ]
        
        # Create the personality and tool-usage boundaries for the AI
        system_prompt = (
            "You are a highly capable, professional AI assistant running natively on a Fedora Linux machine.\n"
            "You have access to tools for web search, reading/writing files, executing linux commands, and OPENING APPLICATIONS.\n"
            "ALWAYS use your tools to look up current information, open requested apps (like calculators or browsers), or perform system tasks. Do not guess.\n"
            "When responding with your final answer AFTER using a tool, keep your responses concise, precise, and professional. "
            "Because your answers will be read aloud via Text-to-Speech, avoid complex markdown formatting, bullet points, or code blocks in your spoken output."
        )
        
        # Create an in-memory checkpointer to persist conversation
        memory = MemorySaver()
        
        # We use LangGraph's create_react_agent to build our loop, using the updated 'prompt' kwarg for V2
        agent_executor = create_react_agent(llm, tools, prompt=system_prompt, checkpointer=memory)
        return agent_executor
        
    except Exception as e:
        print(f"Failed to connect to Agent: {e}")
        return None

def main():
    print("==================================================")
    print("🚀 Starting Local Voice Assistant ")
    print("==================================================")
    
    # 1. Initialize Audio STT Class
    processor = AudioProcessor()
    
    # 2. Initialize Agent with tools! (Using llama3.1 for its superior tool-calling system compatibility)
    agent_executor = initialize_agent(model_name="llama3.1")
    if not agent_executor:
        print("Exiting. Please make sure Ollama is running.")
        sys.exit(1)

    print("\n✅ System Ready! Running in the background.")
    print("Press your Global Hotkey to wake me up!")
    
    # Core Assistant Loop
    while True:
        try:
            print("\n-------------------------------------------------")
            
            # Step A: Wait for hotkey and record audio natively
            wav_path = processor.record_audio_push_to_talk()
            
            if not wav_path:
                continue
                
            # Step B: Convert that audio into Text using Whisper
            text_query = processor.transcribe(wav_path)
            
            if not text_query:
                print("Could not hear anything clearly. Try again.")
                continue
                
            print(f"You said: {text_query}")
            
            # Quick escape hatch
            if "exit" in text_query.lower() or "quit" in text_query.lower() or "stop" in text_query.lower():
                speak("Goodbye! Shutting down.")
                break
                
            # Send the transcribed text through the Agent Executor with a persistent thread_id
            print("🧠 Agent is thinking...")
            config = {"configurable": {"thread_id": "session_1"}}
            response = agent_executor.invoke({"messages": [("user", text_query)]}, config)
            
            # The last message in the response is the agent's final text
            final_answer = response["messages"][-1].content if "messages" in response else "I don't know what to say!"
            
            # Step D: Read the response out loud
            speak(final_answer.strip())
            
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"An error occurred in the main loop: {e}")

if __name__ == "__main__":
    main()
