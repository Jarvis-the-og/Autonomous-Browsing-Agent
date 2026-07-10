# Architecture

The Autonomous Browser Agent uses an Observe -> Decide -> Act loop to complete web tasks.

## The Loop

1. **Observe**: 
   - Uses a "Set-of-Marks" technique to label every interactive element on the page.
   - Extracts page text content for context.
   - Produces a compact textual representation of elements and captures a screenshot.
2. **Decide**: 
   - A `Brain` implementation evaluates the task goal, past history, and current observation to output a structured JSON action.
3. **Act**:
   - The action is translated into browser commands via Playwright.

## Brain Implementations

### 1. LocalLLMBrain (Default)
Fully local inference using Ollama. No API keys, 100% private.
- **Default Model**: `qwen2.5-coder:7b` (provides excellent JSON structured outputs).
- **Reasoning Models**: Supports `<think>` tag extraction for models like `deepseek-r1:8b`.
- **API**: Uses Ollama's `/api/chat` with JSON format enforcement.

### 2. ClaudeBrain
Cloud-based inference using Anthropic's Claude API.
- **Accuracy**: Highest out-of-the-box accuracy for complex tasks.
- **API**: Uses the Anthropic Messages API with Tool Calling to enforce the action schema.

### 3. ScriptedBrain
Deterministic test harness.
- Follows a hardcoded plan matching elements by text. Great for ensuring the browser automation pipeline works without waiting for LLM generation.

## Key Modules

- `perception.py`: Extracts interactive elements, injects Set-of-Marks UI, captures page text.
- `brain.py`: The intelligence layer. Implements `LocalLLMBrain`, `ClaudeBrain`, and `ScriptedBrain`.
- `actions.py`: Bridges the JSON action space to Playwright APIs.
- `agent.py`: Orchestrates the loop and handles state logging/tracing.
- `runner.py`: CLI entry point, sets up the demo site, and launches tasks.
