"""
Each task defines:
  - goal:      natural-language instruction handed to ClaudeBrain (the real
               LLM-driven agent). It only needs the start URL + the task
               description; the LLM figures out the steps itself.
  - start_url: page the browser opens before the loop begins.
  - plan:      an ordered scripted plan used only by ScriptedBrain, for
               running/recording the harness without an API key.
  - max_steps: safety cap on loop iterations.
"""

TASKS = {
    "search": {
        "goal": (
            "Go to the Knowledge Base, search for an article about 'buffer overflow', "
            "and report a one-sentence summary of what you find."
        ),
        "start_url": "index.html",
        "max_steps": 20,
        "plan": [
            {"action": "click", "match": "Knowledge Base"},
            {"action": "type", "match": "Search articles", "text": "buffer overflow", "submit": True},
            {"action": "finish", "extract_selector": "#results", "result": "Search complete."},
        ],
    },
    "compare_products": {
        "goal": (
            "Go to the Store, compare all listed laptops, and add the cheapest laptop that "
            "has a rating of 4.5 or higher to the cart."
        ),
        "start_url": "index.html",
        "max_steps": 12,
        "plan": [
            {"action": "click", "match": "Store"},
            {"action": "click", "match": "NorthBridge Slim 12, price $999"},
            {"action": "finish", "extract_selector": "#cart-status", "result": "Cart updated."},
        ],
    },
    "book_appointment": {
        "goal": (
            "Go to Book Appointment and fill out the form for a 'Security Audit' on "
            "2026-08-14 for Jarvis (jarvis@example.com), then submit it and confirm the booking."
        ),
        "start_url": "index.html",
        "max_steps": 15,
        "plan": [
            {"action": "click", "match": "Book Appointment"},
            {"action": "type", "match": "Enter your full name", "text": "Jarvis"},
            {"action": "type", "match": "Enter your email address", "text": "jarvis@example.com"},
            {"action": "select", "match": "Select a service", "value": "security-audit"},
            {"action": "type", "match": "Preferred date", "text": "2026-08-14"},
            {"action": "click", "match": "Confirm Booking"},
            {"action": "finish", "extract_selector": "#confirmation-box", "result": "Booking submitted."},
        ],
    },
}
