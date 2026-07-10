# Autonomous Browser Agent

A browser automation agent that perceives a live web page, reasons about what to do next, and acts — completing real workflows (search, comparison shopping, form-filling/booking) with minimal human input.

**Three decision-making backends available:**
- **Local (Ollama)** — **DEFAULT**. Runs completely on your machine using open-source models like `qwen2.5-coder:7b` or `deepseek-r1:8b`. No API keys, fully private.
- **Claude (Anthropic API)** — Powerful and accurate using the Anthropic API. Requires an API key.
- **Scripted (deterministic)** — A hardcoded fallback for testing the perception/action loop without AI.

## Tasks Implemented

1. **Knowledge Base Search** — Navigate to the search page, query "buffer overflow", and extract a summary.
2. **Product Comparison** — Read a table of laptops, find the cheapest one with a rating ≥ 4.5, and add to cart.
3. **Appointment Booking** — Fill in a multi-field form (name, email, service dropdown, date), submit, and verify booking.
4. **Custom Tasks** — Provide any task description dynamically via the CLI.

## Running the Agent

### Setup

```bash
pip install -r requirements.txt
playwright install chromium
```

### 1. Fully Local with Ollama (Recommended)

1. Install [Ollama](https://ollama.ai).
2. Start the Ollama server: `ollama serve`.
3. Pull the default model:
   ```bash
   ollama pull qwen2.5-coder:7b
   ```
4. Run the agent:
   ```bash
   python runner.py --brain local --tasks all
   ```

**Model Options**: The default is `qwen2.5-coder:7b`, but you can specify others via `--model`. The agent supports `<think>` tags for reasoning models like DeepSeek.
```bash
ollama pull deepseek-r1:8b
python runner.py --brain local --model deepseek-r1:8b --tasks all
```

### 2. Claude (Anthropic API)

```bash
export ANTHROPIC_API_KEY=sk-ant-...
python runner.py --brain claude --tasks all
```

### 3. Scripted Validation

Validate the harness locally with no AI dependencies:
```bash
python runner.py --brain scripted --tasks all
```

## How It Works

The agent uses a **Set-of-Marks** approach:
1. **Observe**: It injects a script into the page to label every interactive element with a numeric ID, drawing an overlay and taking a screenshot. It also extracts the raw text of the page.
2. **Decide**: The LLM is provided the task goal, history, visible elements text, and full page text. It decides on the single next action.
3. **Act**: Playwright executes the action (click, type, navigate, etc.), and the loop repeats until the LLM returns a `finish` action.

Output for each run is saved in `recordings/` containing the trace JSON, step-by-step screenshots, and a `.webm` video recording of the entire task.
