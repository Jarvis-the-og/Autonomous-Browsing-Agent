"""
Core agent loop.

  observe()  -> label interactive elements (set-of-marks), draw overlay,
                take a screenshot
  decide()   -> ask the brain (ClaudeBrain or ScriptedBrain) for the next
                single action given the task + current observation
  act()      -> execute the action via Playwright
  repeat until the brain calls "finish" or max_steps is hit.

Every step is logged to a JSON trace and every screenshot is saved, in
addition to Playwright's native video recording of the whole session.
"""

import base64
import json
import os
import time

from . import perception, actions


class BrowserAgent:
    def __init__(self, page, brain, task, out_dir, max_steps=20, callback=None):
        self.page = page
        self.brain = brain
        self.task = task
        self.out_dir = out_dir
        self.max_steps = max_steps
        self.history = []
        self.trace = []
        self.callback = callback
        os.makedirs(out_dir, exist_ok=True)

    def observe(self):
        elements = perception.get_page_elements(self.page)
        perception.draw_overlay(self.page)
        screenshot_bytes = self.page.screenshot()
        perception.draw_overlay(self.page)  # keep overlay after any dynamic re-render
        return elements, screenshot_bytes

    def run(self):
        print(f"\n=== TASK: {self.task} ===")
        result = None
        for step in range(1, self.max_steps + 1):
            elements = perception.get_page_elements(self.page)
            perception.draw_overlay(self.page)
            screenshot_bytes = self.page.screenshot(path=os.path.join(self.out_dir, f"step_{step:02d}.png"))
            elements_text = perception.elements_to_text(elements)
            screenshot_b64 = base64.b64encode(screenshot_bytes).decode("utf-8")
            page_text = perception.get_page_text(self.page)

            if self.callback:
                self.callback({
                    "type": "state",
                    "step": step,
                    "screenshot": screenshot_b64,
                    "status": f"Thinking... (Step {step})"
                })

            action = self.brain.next_action(self.task, elements_text, screenshot_b64, self.history, page_text)
            reasoning = action.get("reasoning", "")
            print(f"[step {step}] {action.get('type')} :: {reasoning}")

            if self.callback:
                self.callback({
                    "type": "action",
                    "step": step,
                    "action_type": action.get("type"),
                    "reasoning": reasoning
                })

            self.trace.append({
                "step": step,
                "url": self.page.url,
                "action": action,
                "num_elements": len(elements),
            })

            if action.get("type") == "finish":
                result = action.get("result", "")
                selector = action.get("extract_selector")
                if selector:
                    try:
                        extracted = self.page.inner_text(selector).strip()
                        if extracted:
                            result = f"{result} {extracted}".strip()
                    except Exception:
                        pass
                self.history.append(f"finish -> {result}")
                if self.callback:
                    self.callback({"type": "finish", "result": result})
                break

            try:
                self._dispatch(action)
                self.history.append(self._describe(action))
            except actions.ActionError as e:
                print(f"  ! action error: {e}")
                self.history.append(f"error: {e}")
                if self.callback:
                    self.callback({"type": "error", "error": str(e)})

            time.sleep(0.2)

        self._save_trace(result)
        print(f"=== DONE: {result} ===\n")
        return result

    def _dispatch(self, action):
        actions.execute(self.page, action)

    @staticmethod
    def _describe(action):
        atype = action["type"]
        if atype == "click":
            return f"clicked element {action['element_id']}"
        if atype == "type":
            return f"typed \"{action.get('text','')}\" into element {action['element_id']}"
        if atype == "select":
            return f"selected \"{action['value']}\" on element {action['element_id']}"
        if atype == "navigate":
            return f"navigated to {action.get('value') or action.get('url')}"
        if atype == "scroll":
            return f"scrolled {action.get('direction','down')}"
        if atype == "wait":
            return "waited"
        return atype

    def _save_trace(self, result):
        with open(os.path.join(self.out_dir, "trace.json"), "w") as f:
            json.dump({"task": self.task, "result": result, "steps": self.trace}, f, indent=2)
