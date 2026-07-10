"""
The "brain" decides the next action given the task goal and the current
page state (labeled elements + a screenshot). Three implementations are
provided:

  ClaudeBrain    - genuine autonomous reasoning via the Anthropic Messages
                   API using tool-calling. Requires API key.
  LocalLLMBrain  - fully local reasoning via Ollama (or compatible server).
                   No API key needed; runs on your machine.
  ScriptedBrain  - a deterministic, no-API-key-required fallback that
                   picks actions with simple text-matching heuristics.
                   Useful for testing the execution harness (perception ->
                   action -> browser) end-to-end without network access,
                   and as a reference implementation of the action schema.

All implementations share the same interface: `next_action(task, elements,
screenshot_b64, history) -> dict`.
"""

import base64
import json
import os
import re
import requests

TOOLS = [
    {
        "name": "browser_action",
        "description": (
            "Perform exactly one action in the browser to make progress on the task. "
            "Always act on element IDs shown in the numbered element list, never invent IDs."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "type": {
                    "type": "string",
                    "enum": ["click", "type", "select", "navigate", "scroll", "wait", "finish"],
                },
                "element_id": {"type": "integer", "description": "Target element id (for click/type/select)"},
                "text": {"type": "string", "description": "Text to type (for type)"},
                "submit": {"type": "boolean", "description": "Press Enter after typing"},
                "value": {"type": "string", "description": "Option value to select (for select) or URL (for navigate)"},
                "direction": {"type": "string", "enum": ["up", "down"]},
                "result": {"type": "string", "description": "Final answer / summary when finishing the task"},
                "reasoning": {"type": "string", "description": "One sentence: why this action"},
            },
            "required": ["type"],
        },
    }
]

SYSTEM_PROMPT = """You are an autonomous browser agent. You are given a task and a \
numbered list of interactive elements currently visible on the page (from a \
set-of-marks labeling), plus a screenshot with matching numbered boxes. \
Pick exactly ONE next action via the browser_action tool that makes progress \
toward completing the task. Prefer the fewest steps possible. When the task \
is fully complete, call browser_action with type "finish" and a short result \
string describing what was accomplished. Never fabricate an element id that \
isn't in the provided list."""


class ClaudeBrain:
    """Real LLM-driven decision making via the Anthropic API."""

    def __init__(self, model="claude-sonnet-4-6", api_key=None):
        self.model = model
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY not set. Export it in your shell before running "
                "with --brain claude, e.g.:\n  export ANTHROPIC_API_KEY=sk-ant-..."
            )
        import anthropic  # imported lazily so ScriptedBrain works without the package
        self.client = anthropic.Anthropic(api_key=self.api_key)

    def next_action(self, task, elements_text, screenshot_b64, history, page_text=""):
        history_text = "\n".join(
            f"Step {i+1}: {h}" for i, h in enumerate(history)
        ) or "(no actions taken yet)"

        user_content = [
            {
                "type": "text",
                "text": (
                    f"TASK: {task}\n\n"
                    f"ACTION HISTORY:\n{history_text}\n\n"
                    f"VISIBLE ELEMENTS:\n{elements_text}\n\n"
                    f"PAGE TEXT CONTENT:\n{page_text}\n\n"
                    "The screenshot below has numbered red boxes matching these element ids. "
                    "Choose the next single action."
                ),
            },
            {
                "type": "image",
                "source": {"type": "base64", "media_type": "image/png", "data": screenshot_b64},
            },
        ]

        resp = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            tool_choice={"type": "tool", "name": "browser_action"},
            messages=[{"role": "user", "content": user_content}],
        )

        for block in resp.content:
            if block.type == "tool_use":
                return block.input
        raise RuntimeError("Model did not return a tool_use block")


class LocalLLMBrain:
    """
    Fully local LLM-driven reasoning via Ollama (or any OpenAI-compatible server).
    No API key required; runs entirely on your machine.
    """

    def __init__(self, model="qwen2.5-coder:7b", server_url="http://localhost:11434"):
        self.model = model
        self.server_url = server_url
        self.endpoint = f"{server_url}/api/chat"
        self._check_server()

    def _check_server(self):
        """Verify Ollama is running and the model is available."""
        try:
            resp = requests.get(
                f"{self.server_url}/api/tags",
                timeout=2,
            )
            if resp.status_code not in [200, 404]:
                raise RuntimeError(f"Ollama server returned {resp.status_code}")
        except requests.ConnectionError:
            raise RuntimeError(
                f"Could not connect to Ollama at {self.server_url}. "
                f"Is it running? Try: ollama serve"
            )
        except Exception as e:
            raise RuntimeError(f"Error checking Ollama: {e}")

    def next_action(self, task, elements_text, screenshot_b64, history, page_text=""):
        history_text = "\n".join(
            f"Step {i+1}: {h}" for i, h in enumerate(history[-5:])  # Last 5 steps only
        ) or "(no actions taken yet)"

        system_prompt = """You are an autonomous browser agent.
You must output a single JSON action to make progress on the task.

Valid action types: click, type, select, navigate, scroll, wait, finish.
For click, type, and select, use the element_id from the ELEMENTS list.

Example response (click):
{
  "type": "click",
  "element_id": 5,
  "reasoning": "Clicking the submit button to finish the form"
}

Example response (type):
{
  "type": "type",
  "element_id": 2,
  "text": "john@example.com",
  "submit": false,
  "reasoning": "Entering the email address"
}

Example response (select):
{
  "type": "select",
  "element_id": 4,
  "value": "security-audit",
  "reasoning": "Selecting the security audit service option"
}

Example response (finish):
{
  "type": "finish",
  "result": "Appointment booked successfully.",
  "reasoning": "The confirmation message is visible."
}
"""

        user_prompt = f"""TASK: {task}

HISTORY (last steps):
{history_text}

PAGE TEXT (for context):
{page_text}

ELEMENTS (click-able items on page):
{elements_text}

CRITICAL RULES:
1. Do not repeat actions you just did in the HISTORY.
2. If the HISTORY shows you just completed the final step (e.g. clicked submit, added to cart), your very next action MUST be "finish".
3. RESPOND WITH VALID JSON ONLY.
"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        try:
            resp = requests.post(
                self.endpoint,
                json={
                    "model": self.model,
                    "messages": messages,
                    "stream": False,
                    "format": "json",
                    "options": {
                        "temperature": 0.1,
                        "num_predict": 2048,
                    }
                },
                timeout=300,
            )
            resp.raise_for_status()
        except requests.RequestException as e:
            raise RuntimeError(f"Error calling Ollama: {e}")

        message_content = resp.json().get("message", {}).get("content", "").strip()

        # Handle <think> tags from models like deepseek-r1
        think_match = re.search(r'<think>(.*?)</think>', message_content, flags=re.DOTALL)
        if think_match:
            print(f"  [LLM Thinking]: {think_match.group(1).strip()[:100]}...")
            message_content = re.sub(r'<think>.*?</think>', '', message_content, flags=re.DOTALL).strip()

        # Try multiple strategies to extract action from the response
        action = self._extract_action_from_response(message_content)
        if action:
            # Loop prevention heuristic
            desc = self._describe_action_for_loop_check(action)
            if len(history) >= 1 and history[-1] == desc:
                return {
                    "type": "finish", 
                    "result": "Assumed task complete (prevented loop).", 
                    "reasoning": "I already did this exact action in the previous step. The task must be finished."
                }
            return action

        # Fallback: if parsing fails, wait and retry
        return {
            "type": "wait",
            "reasoning": "Could not parse LLM response, waiting to retry",
        }

    def _describe_action_for_loop_check(self, action):
        atype = action.get("type")
        if atype == "click":
            return f"clicked element {action.get('element_id')}"
        if atype == "type":
            return f"typed \"{action.get('text','')}\" into element {action.get('element_id')}"
        if atype == "select":
            return f"selected \"{action.get('value')}\" on element {action.get('element_id')}"
        if atype == "navigate":
            return f"navigated to {action.get('value') or action.get('url')}"
        return atype

    def _extract_action_from_response(self, response_text):
        """Try multiple strategies to extract JSON action from LLM response."""
        # Strategy 1: Try to parse valid JSON directly
        try:
            json_start = response_text.find("{")
            json_end = response_text.rfind("}") + 1
            if json_start >= 0 and json_end > json_start:
                json_str = response_text[json_start:json_end]
                action = json.loads(json_str)
                return self._build_action_dict(action)
        except (json.JSONDecodeError, ValueError) as e:
            pass

        # Strategy 2: Extract key fields using regex from broken JSON
        action = self._extract_fields_from_broken_json(response_text)
        if action:
            return self._build_action_dict(action)

        print(f"Warning: Could not parse JSON from LLM response")
        print(f"Raw response: {response_text[:200]}")
        return None

    def _extract_fields_from_broken_json(self, text):
        """Extract essential fields from broken JSON using regex."""
        fields = {}

        type_match = re.search(r'"?type"?\s*:\s*"([^"]+)"', text)
        if type_match:
            type_val = type_match.group(1).lower().strip()
            if type_val in ["click", "type", "select", "navigate", "scroll", "wait", "finish"]:
                fields["type"] = type_val

        if "type" not in fields:
            return None

        eid_match = re.search(r'"?element_id"?\s*:\s*(\d+)', text)
        if eid_match:
            eid_val = eid_match.group(1)
            if 0 <= int(eid_val) <= 1000:
                fields["element_id"] = int(eid_val)

        text_match = re.search(r'"?text"?\s*:\s*"([^"]*)"', text)
        if text_match:
            fields["text"] = text_match.group(1)

        val_match = re.search(r'"?(?:value|url)"?\s*:\s*"([^"]+)"', text)
        if val_match:
            val_str = val_match.group(1)
            if fields["type"] == "navigate":
                if val_str.startswith(("http", "/", ".")):
                    fields["value"] = val_str
            else:
                fields["value"] = val_str

        reason_match = re.search(r'"?reasoning"?\s*:\s*"([^"]*)"', text)
        if reason_match:
            fields["reasoning"] = reason_match.group(1)

        result_match = re.search(r'"?result"?\s*:\s*"([^"]*)"', text)
        if result_match:
            fields["result"] = result_match.group(1)

        return fields if "type" in fields else None

    def _build_action_dict(self, action):
        """Convert extracted action dict to standard format."""
        val = action.get("value")
        if val is None:
            val = action.get("url")
            
        return {
            "type": action.get("type", "wait"),
            "element_id": action.get("element_id"),
            "text": action.get("text"),
            "submit": action.get("submit", False),
            "value": val,
            "direction": action.get("direction"),
            "result": action.get("result", ""),
            "reasoning": action.get("reasoning", "Local LLM decision"),
        }


class ScriptedBrain:
    """
    Deterministic fallback brain requiring no API key. It matches the task's
    target phrase against visible element text using simple heuristics, so
    the full perception -> decision -> action -> browser loop can be
    exercised and recorded offline. Each demo task provides its own ordered
    'plan' of (match_text, action_type, extra) steps.
    """

    def __init__(self, plan):
        self.plan = list(plan)
        self.step_index = 0

    def next_action(self, task, elements_text, screenshot_b64, history, page_text=""):
        if self.step_index >= len(self.plan):
            return {"type": "finish", "result": "Scripted plan complete.", "reasoning": "No steps left."}

        step = self.plan[self.step_index]
        self.step_index += 1

        if step["action"] == "finish":
            return {
                "type": "finish",
                "result": step.get("result", "Done."),
                "extract_selector": step.get("extract_selector"),
                "reasoning": "Plan finished.",
            }

        if step["action"] == "navigate":
            return {"type": "navigate", "value": step["url"], "reasoning": f"Navigating to {step['url']}"}

        match_text = step["match"].lower()
        element_id = None
        for line in elements_text.splitlines():
            if match_text in line.lower():
                m = re.match(r"\[(\d+)\]", line)
                if m:
                    element_id = int(m.group(1))
                    break
        if element_id is None:
            return {"type": "wait", "ms": 300, "reasoning": f"Element matching '{step['match']}' not visible yet"}

        if step["action"] == "click":
            return {"type": "click", "element_id": element_id, "reasoning": f"Clicking element matching '{step['match']}'"}
        if step["action"] == "type":
            return {
                "type": "type",
                "element_id": element_id,
                "text": step["text"],
                "submit": step.get("submit", False),
                "reasoning": f"Typing into element matching '{step['match']}'",
            }
        if step["action"] == "select":
            return {
                "type": "select",
                "element_id": element_id,
                "value": step["value"],
                "reasoning": f"Selecting option on element matching '{step['match']}'",
            }

        raise ValueError(f"Unknown scripted action: {step['action']}")

