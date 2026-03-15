# 🤖 Local Agentic Voice Assistant (LAVA)

![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Platform: Linux (Wayland/X11)](https://img.shields.io/badge/Platform-Fedora_Linux-blue)
![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-green)
![Local AI](https://img.shields.io/badge/100%25-Offline_AI-success)

A highly advanced, 100% local, autonomous voice-driven AI assistant built natively for Linux environments. It leverages the power of **LangGraph**, **Ollama (Llama 3.1)**, **Faster-Whisper (STT)**, and **Piper (TTS)**. 

Unlike standard conversational chatbots, this AI is an **Agent**—it possesses conversational memory and autonomously decides when to use system tools (web search, file management, terminal execution, GUI interactions) to accomplish complex tasks without relying on external cloud APIs.

---

## 🏗️ High-Level System Architecture

The architecture relies on a highly decoupled, event-driven pipeline optimized for Linux (Wayland).

```mermaid
flowchart TD
    A[User] -->|Global Hotkey<br>Ctrl+Space| B(trigger.py)
    B -->|Unix Socket Signal| C(main.py / Background Loop)
    
    subgraph Audio Processing
        C -->|Starts Recording| D[sounddevice <br> int16 PCM Buffer]
        D -->|Saves temporary| E(recording.wav)
        E -->|Faster-Whisper| F{Transcription}
    end
    
    subgraph LLM Agent Orchestration
        F -->|Text Intent| G(LangGraph create_react_agent)
        G <-->|Fetch/Save Context| H[(MemorySaver Checkpointer)]
        G <-->|System Prompt & Intent| I[Ollama <br> Llama 3.1:8b]
    end

    subgraph Autonomous Tools
        I -->|Triggers Tool| J{Tool Invocation}
        J -.-> K[Web Search <br> ddgs]
        J -.-> L[Desktop Helper <br> xdg-open/subprocess]
        J -.-> M[Linux Helper <br> bash/subprocess]
        J -.-> N[Dev Helper <br> File I/O]
    end
    
    J -->|Passes result back| G
    G -->|Generates Final Response| O(Text-to-Speech)
    
    subgraph Voice Synthesis
        O -->|Raw Text| P[Piper TTS <br> Amy.onnx]
        P -->|Raw Audio Stream| Q[aplay <br> Audio Out]
    end
    
    Q -->|Speaks Answer| A
```

---

## 📊 Data Flow Diagrams (DFD)

### Level 0 DFD: Context Diagram
```mermaid
graph LR
    U[User] -- "Voice Command / Hotkey" --> S((Agentic System))
    S -- "Audio Response" --> U
    S -- "Executes GUI/Bash" --> OS[Linux OS]
    S -- "HTTP Requests" --> Web[Internet]
```

### Level 1 DFD: Internal Processing Flow
```mermaid
graph TD
    User[/User Audio Data/] -->|Mic Input| STT(Speech-to-Text Process)
    STT -->|Raw Text String| Agent Orchestrator
    
    Agent Orchestrator -->|Query context| Memory[(Conversation Memory)]
    Memory -->|Previous messages| Agent Orchestrator
    
    Agent Orchestrator -->|Tool schema + Query| LLM((Ollama Inference))
    LLM -->|Decision: Run Tool?| Agent Orchestrator
    
    Agent Orchestrator -->|Executes Code| Tools[[Tool Box]]
    Tools -->|Read/Write| FS[(File System)]
    Tools -->|Scrape| WWW((Web Search))
    Tools -->|Result Data| Agent Orchestrator
    
    Agent Orchestrator -->|Final Clean Text| TTS(Text-to-Speech Process)
    TTS -->|Raw PCM Stream| Speaker[/Hardware Speaker/]
```

---

## 📂 Project Structure & Directory Tree

```text
local_assistant/
│
├── main.py                     # Main orchestrator loop (LangGraph, Memory, Event Loop)
├── trigger.py                  # Lightweight IPC socket trigger for Global Hotkey activation
├── requirements.txt            # Python dependencies (pip)
├── README.md                   # System documentation
│
├── audio/                      # Audio subsystem (Intake and Outputs)
│   ├── __init__.py
│   ├── stt.py                  # Sounddevice recording + Faster-Whisper transcription
│   └── tts.py                  # Piper TTS synthesis piped to native `aplay`
│
├── tools/                      # Autonomous capabilities (LangChain @tool decorators)
│   ├── __init__.py
│   ├── desktop_helper.py       # Spawns detached GUI applications bypassing Wayland rules
│   ├── developer_helper.py     # Local filesystem read/write operations
│   ├── linux_helper.py         # Sandbox bash executor (with manual safety prompts)
│   └── web_search.py           # DuckDuckGo integration for real-time data fetching
│
├── voices/                     # Local offline Voice/Neural Models
│   ├── en_US-amy-medium.onnx        # Piper TTS execution matrix
│   ├── en_US-amy-medium.onnx.json   # Piper TTS configuration
│   └── voices.json                  # Piper index manifest
│
└── venv/                       # Isolated Python Virtual Environment
```

---

## ✨ Feature Breakdown

### 1. Zero-Latency Global Activation
Running background `input()` listeners inside a Wayland graphics architecture is notoriously difficult due to anti-keylogger sandbox security. 
- **Solution:** We use a `Unix Socket` server embedded in the agent's background process. Binding `trigger.py` to a GNOME hardware shortcut (`Ctrl+Space`) securely pings the listening daemon to record audio with **0% idle CPU utilization**.

### 2. Conversational Memory Checkpointing
Rather than treating each prompt as an isolated event, LangGraph's `MemorySaver` preserves the chat history in memory. 
- Allows the use of pronouns regarding previous queries ("What is the capital of France?" -> "How old is its president?").
- Tracks the result of previous tool executions, preventing redundant API calls.

### 3. Native Agentic Tool Calling
The system utilizes Meta's `Llama 3.1:8b`, an LLM uniquely fine-tuned for structured tool-calling schema. 
If the user asks: *"Check my free memory"*.
1. LangChain detects the OS intent.
2. The LLM binds to `linux_helper.py`.
3. The LLM intrinsically writes the bash command `free -h`.
4. The Python subprocess executes it, parses the STDOUT string table, and returns it to the LLM.
5. The LLM formulates a casual, human-readable audio response.

---

## 🚀 Setup & Installation Guide

### Prerequisites
- **OS:** Linux (Tested on Fedora 40+)
- **Python:** 3.10+
- **LLM Server:** [Ollama](https://ollama.ai/)
- System dependencies: `aplay` (usually pre-installed via ALSA)

### 1. Prepare Local Services
Ensure Ollama is running and pull the core model:
```bash
ollama pull llama3.1
```

### 2. Python Environment Build
Create the project dependencies:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Voice Model Setup
1. Download the `en_US-amy-medium.onnx` model from the [Piper Github releases](https://github.com/rhasspy/piper).
2. Place both the `.onnx` and `.onnx.json` files inside the `/voices/` directory.

### 4. Global Hotkey Integration (Wayland GNOME)
To wake the assistant up from any application:
1. Open GNOME **Settings** > **Keyboard** > **Custom Shortcuts**
2. **Name:** `Wake AI Agent`
3. **Command:** *(Use absolute paths)*
   `/home/USER/path/to/venv/bin/python /home/USER/path/to/trigger.py`
4. **Shortcut:** `Ctrl + Space`

### 5. Execution
Run the orchestrator silently in the background of a terminal workspace:
```bash
./venv/bin/python main.py
```
*Wait for the "✅ System Ready! Running in the background" prompt. Then, simply press your hardware hotkey to begin speaking.*

---

## 🔮 Roadmap / Future Tools
- [ ] **Vision Engine:** Integrate `llama3.2-vision` to capture screenshots and allow the AI to "see" your desktop when debugging code.
- [ ] **Clipboard Manager:** Read/Write directly to the system clipboard buffer utilizing `wl-clipboard`.
- [ ] **Calendar Introspection:** Sync with local `.ics` or Thunderbird calendars to automatically schedule and read user events.
