# Tech Stack - Quick Reference

## 🏗️ Core Technologies

### Language & Runtime
- **Python 3.7+** - Primary programming language
- **Windows/Linux/macOS** - Cross-platform support

### Browser Automation
- **Playwright ≥1.56.0** - Browser control framework
- **Chromium** - Headless/headed browser engine
- **WebDriver Protocol** - Browser communication standard

### AI & Language Models
- **Ollama** - Local LLM runtime (DEFAULT)
  - qwen2.5-coder:7b - Default model
  - deepseek-r1:8b - Reasoning model
  - llama3.2:1b - Lightweight option
- **Claude 3.5 Sonnet** (Anthropic) - Optional cloud API
- **Custom Logic** - Scripted/deterministic fallback

### Web Technologies
- **HTML5** - Demo website markup
- **CSS3** - Styling
- **JavaScript** - Page element injection
- **DOM API** - Element detection

### Data Formats
- **JSON** - LLM prompts/responses, traces
- **PNG** - Screenshots
- **WebM** - Video recordings
- **Base64** - Image encoding

---

## 📦 Python Dependencies

```
playwright>=1.56.0      # Browser automation
anthropic>=0.40.0       # Claude API client
requests>=2.28.0        # HTTP client for Ollama
```

Built-in libraries:
- `json` - Data serialization
- `re` - Regex for JSON repair
- `base64` - Image encoding
- `threading` - Concurrent operations
- `http.server` - Web server

---

## 🌐 External Services & APIs

### Local (Default)
- **Ollama Server** - localhost:11434 (HTTP REST)
- **Chromium Browser** - localhost (WebDriver)

### Cloud (Optional)
- **Anthropic Claude** - api.anthropic.com (HTTPS)

### Communication Protocols
- **HTTP/REST** - Ollama inference requests
- **HTTPS** - Claude API calls
- **WebSocket** - Playwright browser control

---

## 🗂️ Project Structure

```
agent/
├── perception.py      # Element detection (JavaScript + DOM)
├── actions.py         # Action execution (click, type, navigate)
├── brain.py           # LLM integration (Ollama, Claude, Scripted)
├── agent.py           # Main loop (observe-decide-act)
└── tasks.py           # Task definitions

demo_site/
├── index.html         # Home page
├── products.html      # Products listing
├── search.html        # Knowledge base search
├── booking.html       # Appointment booking
└── style.css          # Styling

runner.py             # CLI interface & orchestration
requirements.txt      # Python dependencies
```

---

## 🔄 Data Flow Diagram

```
User Input (CLI)
    ↓
Task Definition (JSON)
    ↓
Perception Layer (Python + JavaScript)
    ├─ Screenshot (PNG)
    ├─ Element IDs (1,2,3...)
    └─ Text extraction
    ↓
Reasoning Layer (LLM)
    ├─ Ollama (qwen2.5-coder:7b)
    ├─ Claude (Anthropic API)
    └─ Scripted (fallback)
    ↓
Response Parsing (JSON + Regex)
    └─ Extract: type, element_id, text, value
    ↓
Action Layer (Playwright)
    ├─ Click, Type, Navigate, Select, Scroll, Wait
    └─ Chromium Browser Execution
    ↓
Recording & Output
    ├─ trace.json (log)
    ├─ step_NN.png (screenshots)
    └─ custom.webm (video)
```

---

## 🎯 Technology Roles

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Perception** | Python + JS + DOM | See what's on page |
| **Reasoning** | LLM (Ollama/Claude) | Decide what to do |
| **Action** | Playwright + Chromium | Execute decisions |
| **Recording** | WebM + PNG + JSON | Capture execution |
| **Orchestration** | Python + HTTP | Tie it all together |

---

## ⚡ Key Features by Tech

### Playwright (Browser Automation)
- ✅ Headless & headed modes
- ✅ Cross-browser (Chromium, Firefox, WebKit)
- ✅ Screenshot & video recording
- ✅ Element waiting & retries
- ✅ JavaScript execution

### Ollama (Local LLM)
- ✅ No API key needed
- ✅ 100% private
- ✅ Multiple model options
- ✅ Fast inference
- ✅ Supports reasoning models

### Claude (Cloud LLM)
- ✅ Best accuracy
- ✅ High-quality reasoning
- ✅ Fast API responses
- ✅ No local setup needed
- ✅ Requires API key

### Set-of-Marks (Element Detection)
- ✅ Numeric IDs (1,2,3...)
- ✅ Overlay visualization
- ✅ No selector generation needed
- ✅ LLM-friendly format
- ✅ Deterministic labeling

---

## 🚀 Performance Metrics

| Operation | Time | Tech |
|-----------|------|------|
| Screenshot capture | 500ms | Playwright |
| Element extraction | 1s | JavaScript + DOM |
| Ollama inference | 10-30s | Ollama |
| Claude inference | 1-5s | Anthropic API |
| Action execution | 100-500ms | Playwright |
| Full loop (step) | 15-40s | All combined |

---

## 🔐 Security/Privacy by Component

| Component | Local Only? | Privacy | Notes |
|-----------|-----------|---------|-------|
| Playwright + Chromium | ✅ Yes | ✅ Full | No external calls |
| Ollama + Local Models | ✅ Yes | ✅ Full | No data leaves machine |
| Claude API | ❌ No | ⚠️ Shared | Sent to Anthropic servers |
| Demo Website | ✅ Yes | ✅ Full | Localhost only |
| Trace/Logs | ✅ Yes | ✅ Full | Stored locally |

---

## 📊 Architecture Pattern

### Observe-Decide-Act Loop
```
┌─────────────────────────────────────┐
│                                     │
│  1. OBSERVE                         │
│     ├─ Screenshot (Playwright)      │
│     ├─ Element extraction (DOM)     │
│     └─ Text parsing (Python)        │
│                                     │
│  2. DECIDE                          │
│     ├─ LLM inference (Ollama)       │
│     ├─ Response parsing (JSON)      │
│     └─ Action selection             │
│                                     │
│  3. ACT                             │
│     ├─ Execute action (Playwright)  │
│     ├─ Wait for results (WebDriver) │
│     └─ Record output                │
│                                     │
│  Loop until "finish" or max_steps   │
│                                     │
└─────────────────────────────────────┘
```

---

## 🎓 Technology Learning Map

```
Getting Started
├─ Playwright Docs (browser automation)
├─ Ollama Setup (local LLM)
└─ Python Basics (core language)

Core Understanding
├─ Set-of-Marks (element labeling)
├─ HTTP/REST APIs (Ollama communication)
├─ JSON Parsing (response handling)
└─ WebDriver Protocol (browser control)

Advanced Topics
├─ Prompt Engineering (LLM instructions)
├─ Regex Patterns (JSON repair)
├─ Error Handling (fallback strategies)
└─ Performance Tuning (optimization)
```

---

## 🔧 Alternatives & Comparisons

### Browser Automation
| Tool | Pros | Cons |
|------|------|------|
| **Playwright** ✅ | Modern, fast, multi-browser | Newer ecosystem |
| Selenium | Mature, wide browser support | Slower, harder to debug |
| Puppeteer | Fast, good docs | Chrome/Edge only |

### Local LLMs
| Tool | Pros | Cons |
|------|------|------|
| **Ollama** ✅ | Easy setup, many models | Lower performance |
| LM Studio | GPU support | More complex setup |
| Hugging Face | Large model library | Requires more setup |

### Cloud LLMs
| Service | Pros | Cons |
|---------|------|------|
| **Claude** ✅ | Excellent accuracy, fast | Requires API key, costs |
| GPT-4 | Very powerful | Higher costs |
| Gemini | Good accuracy | Different API |

---

## 📈 Technology Timeline

```
2021-2022: Playwright & Anthropic founded
2023: Ollama released
2024: DeepSeek & reasoning models emerge
2025: Current project - combining all three
```

---

## 🎯 Why These Technologies?

| Tech | Reason |
|------|--------|
| **Playwright** | Best modern browser automation framework |
| **Ollama** | Easiest local LLM setup (literally 2 commands) |
| **Claude** | Most advanced reasoning (optional) |
| **Set-of-Marks** | LLMs don't need to generate selectors |
| **JSON** | Universal, LLMs understand it well |
| **Python** | Best ecosystem for ML + automation |
| **WebM** | Good video compression + support |

---

## 🌟 Unique Technology Combinations

This project uniquely combines:
1. **Real-time perception** (screenshots + DOM)
2. **Language model reasoning** (Ollama or Claude)
3. **Deterministic execution** (Playwright)
4. **Graceful degradation** (3-tier JSON parsing)
5. **Local-first design** (Ollama default)
6. **Complete recording** (video + trace + screenshots)

Result: An intelligent, autonomous, deterministic browser agent!

---

**See TECHNOLOGIES.md for the complete in-depth guide.**
