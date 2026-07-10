"""
Action layer. Executes a structured action dict against a Playwright page.

Every action operates on the numeric `data-agent-id` labels assigned by
perception.py, so the agent's "brain" never has to produce CSS selectors
or XPaths -- just an element id and, if relevant, a value.
"""

import time


class ActionError(Exception):
    pass


def _locator(page, element_id):
    loc = page.locator(f'[data-agent-id="{element_id}"]')
    if loc.count() == 0:
        raise ActionError(f"No element found with id {element_id}")
    return loc.first


def execute(page, action: dict, log=None):
    """
    action schema:
      {"type": "click", "element_id": 3}
      {"type": "type", "element_id": 5, "text": "hello", "submit": false}
      {"type": "select", "element_id": 7, "value": "security-audit"}
      {"type": "navigate", "url": "..."}
      {"type": "scroll", "direction": "down"}
      {"type": "wait", "ms": 500}
      {"type": "extract"}          # returns page text, no browser mutation
      {"type": "finish", "result": "..."}
    """
    atype = action.get("type")

    if atype == "navigate":
        url = action.get("url") or action.get("value")
        if not url:
            raise ActionError("navigate action requires 'url' or 'value'")
        
        if not url.startswith(("http://", "https://", "file://")):
            import urllib.parse
            url = urllib.parse.urljoin(page.url, url)
            
        page.goto(url, wait_until="load")

    elif atype == "click":
        el = _locator(page, action["element_id"])
        el.scroll_into_view_if_needed()
        el.click()
        page.wait_for_timeout(300)

    elif atype == "type":
        el = _locator(page, action["element_id"])
        el.scroll_into_view_if_needed()
        input_type = (el.get_attribute("type") or "").lower()
        if input_type in ("date", "color", "range", "month", "week", "time"):
            el.fill(action["text"])
        else:
            el.click()
            el.fill("")
            el.type(action["text"], delay=15)
        if action.get("submit"):
            el.press("Enter")
        page.wait_for_timeout(200)

    elif atype == "select":
        el = _locator(page, action["element_id"])
        el.select_option(action["value"])
        page.wait_for_timeout(200)

    elif atype == "scroll":
        direction = action.get("direction", "down")
        delta = 600 if direction == "down" else -600
        page.mouse.wheel(0, delta)
        page.wait_for_timeout(150)

    elif atype == "wait":
        page.wait_for_timeout(action.get("ms", 500))

    elif atype == "extract":
        pass  # no-op mutation; caller reads page content separately

    elif atype == "finish":
        pass  # handled by the agent loop

    else:
        raise ActionError(f"Unknown action type: {atype}")

    if log is not None:
        log.append({"t": time.time(), "action": action})
