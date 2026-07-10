# Technologies Used - Autonomous Browser Agent

## 📊 Technology Stack Overview

```
┌─────────────────────────────────────────────────────────────┐
│            AUTONOMOUS BROWSER AGENT                         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Frontend/UI Layer:                                        │
│  ├─ HTML5 / CSS3 (demo_site/)                              │
│  └─ Web Forms & Interactive Elements                       │
│                                                             │
│  Browser Automation:                                       │
│  ├─ Playwright (1.56.0+) - Browser control                │
│  └─ Chromium - Browser engine                              │
│                                                             │
│  AI/Language Models:                                       │
│  ├─ Ollama - Local LLM runtime                             │
│  │  ├─ qwen2.5-coder:7b (default)                          │
│  │  ├─ deepseek-r1:8b                                      │
│  │  └─ Other open-source models                            │
│  ├─ Claude (Anthropic) - Cloud LLM                         │
│  └─ Custom scripted logic (fallback)                       │
│                                                             │
│  Backend/Core Logic:                                       │
│  ├─ Python 3.7+ - Core language                            │
│  │  ├─ agent/perception.py - Element detection             │
│  │  ├─ agent/actions.py - Action execution                 │
│  │  ├─ agent/brain.py - LLM integration                    │
│  │  ├─ agent/agent.py - Main loop                          │
│  │  └─ agent/tasks.py - Task definitions                   │
│  ├─ HTTP/WSGI server - Serve demo site                     │
│  └─ JSON - Data serialization                              │
│                                                             │
│  Communication:                                            │
│  ├─ HTTP/REST - Ollama API calls                           │
│  ├─ WebSocket - Playwright communication                   │
│  └─ JSON - Structured data exchange                        │
│                                                             │
│  Recording & Output:                                       │
│  ├─ WebM video encoding - Session recording                │
│  ├─ PNG - Screenshots                                      │
│  └─ JSON - Trace logs                                      │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔧 Detailed Technology List

### Core Runtime
| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.7+ | Core programming language |
| Windows/Linux/macOS | - | Supported operating systems |

### Browser Automation
| Technology | Version | Purpose |
|------------|---------|---------|
| **Playwright** | ≥1.56.0 | Browser control & automation |
| **Chromium** | Latest | Headless/headed browser |
| **WebDriver Protocol** | - | Browser communication |

### Language Models & AI
| Technology | Type | Purpose |
|------------|------|---------|
| **Ollama** | Local LLM Runtime | Run open-source models locally |
| **qwen2.5-coder:7b** | LLM Model | Default reasoning model (7B params) |
| **deepseek-r1:8b** | LLM Model | Reasoning model with `<think>` tags |
| **Claude 3.5 Sonnet** | Cloud LLM | Optional high-accuracy model (Anthropic API) |
| **llama3.2:1b** | Small LLM | Lightweight option for resource-constrained systems |

### Python Libraries
| Library | Version | Purpose |
|---------|---------|---------|
| **playwright** | ≥1.56.0 | Browser automation |
| **anthropic** | ≥0.40.0 | Claude API client |
| **requests** | ≥2.28.0 | HTTP client for Ollama API |
| **json** | Built-in | JSON parsing & serialization |
| **re** | Built-in | Regex for JSON repair |
| **base64** | Built-in | Image encoding for LLM |

### Web Technologies
| Technology | Purpose |
|-----------|---------|
| **HTML5** | Demo site markup (demo_site/*.html) |
| **CSS3** | Styling (demo_site/style.css) |
| **JavaScript** | Element injection & labeling |
| **DOM API** | Interactive element detection |

### APIs & Protocols
| API | Endpoint | Purpose |
|-----|----------|---------|
| **Ollama API** | http://localhost:11434 | Local model inference |
| **Anthropic API** | https://api.anthropic.com | Claude LLM access |
| **Playwright API** | localhost:WebSocket | Browser control |

### Data Formats
| Format | Usage |
|--------|-------|
| **JSON** | LLM prompts, responses, trace logs |
| **PNG** | Screenshots (step_NN.png) |
| **WebM** | Session video recordings |
| **Base64** | Image encoding for LLM |
| **Plain Text** | Element descriptions |

### Infrastructure & Deployment
| Component | Technology |
|-----------|-----------|
| Web Server | Python's http.server (WSGI-like) |
| Threading | Python threading module |
| Process Management | Python subprocess / Playwright sync |
| File I/O | Python pathlib / os module |

---

## 🎯 Architecture Layers

### 1. **Perception Layer**
- **Technology**: Python + JavaScript (DOM injection)
- **Purpose**: Extract page state
- **Components**:
  - `perception.py` - Element detection
  - Set-of-Marks approach (numeric IDs on elements)
  - Screenshot capture with overlay

### 2. **Reasoning Layer**
- **Technology**: LLM (Ollama, Claude, or Scripted)
- **Purpose**: Decide next action
- **Components**:
  - `brain.py` - LLM integration
  - Prompt engineering
  - Response parsing & validation
  - JSON repair for small models

### 3. **Action Layer**
- **Technology**: Playwright + Chromium
- **Purpose**: Execute decisions
- **Components**:
  - `actions.py` - Action dispatching
  - Click, type, select, navigate, scroll, wait
  - Error handling & retry logic

### 4. **Orchestration Layer**
- **Technology**: Python core
- **Purpose**: Tie it all together
- **Components**:
  - `agent.py` - Main loop
  - `runner.py` - CLI interface
  - `tasks.py` - Task definitions
  - Output recording

---

## 💾 Data Flow

```
┌──────────────────────────────────────────────────────────┐
│ 1. USER INPUT                                            │
│    Custom task description via CLI                       │
└──────────┬───────────────────────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────────────────────┐
│ 2. PERCEPTION (perception.py)                            │
│    - Inject JS to label elements (1, 2, 3...)            │
│    - Draw overlay on page                                │
│    - Capture screenshot (PNG)                            │
│    - Extract element text & page text                    │
└──────────┬───────────────────────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────────────────────┐
│ 3. REASONING (brain.py)                                  │
│    - Build prompt with task + screenshot + elements      │
│    - Send to Ollama via HTTP/REST (JSON)                 │
│    - Parse LLM response (JSON)                           │
│    - Validate & repair malformed JSON (Regex)            │
│    - Extract action: click/type/select/navigate/etc.     │
└──────────┬───────────────────────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────────────────────┐
│ 4. ACTION (actions.py + Playwright)                      │
│    - Dispatch action to Playwright                       │
│    - Execute in browser via WebDriver Protocol           │
│    - Handle errors & retries                             │
└──────────┬───────────────────────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────────────────────┐
│ 5. RECORDING (agent.py)                                  │
│    - Save screenshot (PNG)                               │
│    - Log step to trace.json                              │
│    - Playwright records video (WebM)                     │
│    - Loop until finish or max_steps                      │
└──────────┬───────────────────────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────────────────────┐
│ 6. OUTPUT                                                │
│    recordings/custom/                                    │
│    ├─ custom.webm (video)                                │
│    ├─ trace.json (log)                                   │
│    ├─ step_01.png                                        │
│    ├─ step_02.png                                        │
│    └─ ...                                                │
└──────────────────────────────────────────────────────────┘
```

---

## 🌐 Network & API Integration

### Ollama Integration
```
Agent ──── HTTP POST ────────► Ollama Server (localhost:11434)
           {
             "model": "qwen2.5-coder:7b",
             "prompt": "TASK: ...",
             "stream": false,
             "temperature": 0.2,
             "num_predict": 80
           }
                    ◄────── {"response": "{...action...}"}
```

### Anthropic Claude Integration
```
Agent ──── HTTPS POST ──────► api.anthropic.com/v1/messages
           {
             "model": "claude-3-5-sonnet",
             "messages": [...],
             "max_tokens": 1024
           }
                    ◄────── {"content": [...]}
```

### Browser Control (Playwright)
```
Agent ──── WebDriver Protocol ──► Chromium Process
           (via Playwright SDK)
           
Commands: click, type, navigate, screenshot, goto
           
           ◄────── Screen state, element tree
```

---

## 📦 Key Dependencies & Versions

### Production Dependencies
```python
playwright>=1.56.0          # Browser automation framework
anthropic>=0.40.0           # Claude API client
requests>=2.28.0            # HTTP client for Ollama API
```

### System Requirements
```
Python 3.7+
Chromium/Chrome (installed via playwright install chromium)
Ollama (for local brain option)
```

### Optional
```
ANTHROPIC_API_KEY           # For Claude brain
```

---

## 🎨 Design Patterns Used

### 1. **Strategy Pattern** (Brain types)
```python
class Brain:
    def next_action(self, task, elements, screenshot, history):
        pass

class LocalLLMBrain(Brain):      # Ollama implementation
class ClaudeBrain(Brain):        # Anthropic implementation
class ScriptedBrain(Brain):      # Deterministic implementation
```

### 2. **Observer Pattern** (Agent loop)
```python
for step in range(max_steps):
    elements = observe()          # Observe state
    action = decide(elements)     # Decide action
    act(action)                   # Execute action
    record(step)                  # Record result
```

### 3. **Adapter Pattern** (Set-of-Marks)
```python
# Convert page elements to agent-friendly format
elements = get_page_elements()           # DOM elements
elements_text = elements_to_text(elements)  # Numbered IDs (1,2,3...)
# Agent talks to numbered IDs instead of CSS selectors
```

### 4. **Fallback Pattern** (JSON parsing)
```python
try:
    action = json.loads(response)        # Tier 1: Direct
except:
    action = fix_and_parse(response)     # Tier 2: Repair
except:
    action = extract_via_regex(response) # Tier 3: Extract
except:
    action = {"type": "wait"}            # Fallback: Wait
```

---

## 🔄 Process Flow

### Local Execution (Ollama)
```
User Machine
├─ Python process (runner.py)
│  ├─ Ollama client
│  └─ Playwright client
├─ Ollama Server
│  └─ LLM (qwen2.5-coder:7b, etc.)
├─ Chromium Browser
│  └─ Page content
└─ File system
   └─ recordings/
```

### Cloud Execution (Claude)
```
User Machine
├─ Python process (runner.py)
│  ├─ Anthropic API client (HTTPS)
│  └─ Playwright client
├─ Anthropic Servers (Cloud)
│  └─ Claude LLM
├─ Chromium Browser
│  └─ Page content
└─ File system
   └─ recordings/
```

---

## 🎯 Tech Choices Rationale

| Choice | Why |
|--------|-----|
| **Playwright** | Better than Selenium - modern, fast, cross-browser |
| **Ollama** | Local inference, privacy, no API costs |
| **Set-of-Marks** | Better than selectors - LLMs generate valid numeric IDs |
| **JSON** | Universal format, LLMs understand it well |
| **WebM** | Good compression for videos, widely supported |
| **Python** | Excellent ecosystem for ML/automation |
| **HTTP for Ollama** | Lightweight, standard, easy to debug |
| **Regex fallback** | Handle malformed JSON from small models |

---

## 📊 Technology Comparison

| Aspect | Ollama (Local) | Claude (Cloud) | Scripted (Demo) |
|--------|---|---|---|
| **Runtime** | Local Python | Remote API | Local Python |
| **Cost** | Free | Per-token | Free |
| **Privacy** | 100% Local | Data sent to cloud | 100% Local |
| **Accuracy** | Good (7B model) | Excellent | Perfect (predetermined) |
| **Speed** | Slow (depends on hardware) | Fast | Instant |
| **Dependencies** | Ollama + models | API key | None |
| **Internet Required** | No | Yes | No |

---

## 🚀 Performance Characteristics

| Component | Typical Performance |
|-----------|-------------------|
| Perception (screenshot + element extraction) | 500ms - 2s |
| LLM inference (Ollama qwen2.5-coder:7b) | 10-30s |
| LLM inference (Claude API) | 1-5s |
| Action execution (click, type, etc.) | 100-500ms |
| Full loop (one step) | 15-40s (local) / 3-10s (cloud) |

---

## 🔐 Security & Privacy

### Local (Ollama)
✅ All processing happens locally
✅ No data sent to external servers
✅ Full privacy and control

### Cloud (Claude)
⚠️ Task and screenshots sent to Anthropic
⚠️ Best practices: Don't use sensitive data
✅ Anthropic has strong privacy policies

### General
✅ No credentials stored in code
✅ HTTPS used for all external APIs
✅ Trace logs contain only non-sensitive actions

---

## 📚 Technology Documentation

### Official Docs
- **Playwright**: https://playwright.dev
- **Ollama**: https://ollama.ai
- **Anthropic Claude**: https://docs.anthropic.com
- **Python**: https://docs.python.org

### Key Concepts
- **Set-of-Marks**: Labeling page elements with numeric IDs
- **WebDriver Protocol**: Standard for browser automation
- **WSGI**: Web Server Gateway Interface (for HTTP server)
- **JSON-RPC**: Used internally by Playwright

---

## 🎓 Learning Path

To understand this project:

1. **Basics** - Read about browser automation (Playwright)
2. **Perception** - Understand Set-of-Marks approach
3. **LLM Integration** - Learn about prompting and API calls
4. **Architecture** - Grasp the observe-decide-act loop
5. **Advanced** - JSON parsing, error handling, fallback strategies

---

## 🔬 Tech Stack Summary

**Frontend**: HTML5, CSS3, JavaScript
**Backend**: Python 3.7+, HTTP/REST
**Browser Automation**: Playwright + Chromium
**AI/ML**: Ollama (local), Claude (cloud), custom logic
**Data**: JSON, PNG, WebM, Base64
**Communication**: HTTP, WebSocket, WebDriver Protocol
**Recording**: WebM encoding, PNG screenshots
**Storage**: Local filesystem, JSON traces

**Total**: ~7 major technologies, ~25 supporting libraries

---

This is a modern, well-architected stack combining browser automation, language models, and web technologies to create an intelligent, autonomous web agent!
