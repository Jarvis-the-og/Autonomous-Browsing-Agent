#!/usr/bin/env python3
"""
Usage:
  python3 runner.py --brain scripted --tasks all
  python3 runner.py --brain claude   --tasks search,book_appointment
  python3 runner.py --brain local    --tasks all
  python3 runner.py --brain local    --tasks custom          (interactive input)
  ANTHROPIC_API_KEY=sk-ant-... python3 runner.py --brain claude --tasks all

Serves demo_site/ on localhost, drives a real Chromium instance through
each task with the BrowserAgent loop, and records a .webm video per task
plus a JSON trace and numbered screenshots.

For --brain local (fully offline with Ollama):
  1. Install Ollama: https://ollama.ai
  2. ollama pull mistral  (or: neural-chat, llama2, etc.)
  3. ollama serve (in another terminal)
  4. python3 runner.py --brain local --tasks all --headed

For custom tasks via text input:
  - Use: python3 runner.py --brain local --tasks custom --headed
  - The agent will prompt you to enter any task description
  - Examples: "Search for machine learning articles"
             "Find the cheapest product with 4+ star rating"
             "Navigate to the contact form and submit it"
"""

import argparse
import http.server
import os
import shutil
import socketserver
import sys
import threading
import time

from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agent.agent import BrowserAgent
from agent.brain import ClaudeBrain, LocalLLMBrain, ScriptedBrain
from agent.tasks import TASKS

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE_DIR = os.path.join(ROOT, "demo_site")
REC_DIR = os.path.join(ROOT, "recordings")


def start_server(port):
    handler = lambda *a, **kw: http.server.SimpleHTTPRequestHandler(*a, directory=SITE_DIR, **kw)
    httpd = socketserver.TCPServer(("127.0.0.1", port), handler)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd


def run_task(playwright, task_name, task_def, brain_kind, headless, base_url, model=None, ollama_url=None):
    task_out = os.path.join(REC_DIR, task_name)
    if os.path.exists(task_out):
        shutil.rmtree(task_out)
    os.makedirs(task_out, exist_ok=True)

    browser = playwright.chromium.launch(headless=headless, args=["--window-size=1280,900"])
    context = browser.new_context(
        viewport={"width": 1280, "height": 900},
        record_video_dir=task_out,
        record_video_size={"width": 1280, "height": 900},
    )
    page = context.new_page()
    page.goto(f"{base_url}/{task_def['start_url']}", wait_until="load")

    if brain_kind == "claude":
        brain = ClaudeBrain()
        goal = task_def["goal"]
    elif brain_kind == "local":
        kwargs = {}
        if model: kwargs["model"] = model
        if ollama_url: kwargs["server_url"] = ollama_url
        brain = LocalLLMBrain(**kwargs)
        goal = task_def["goal"]
    else:
        brain = ScriptedBrain(task_def["plan"])
        goal = task_def["goal"]

    agent = BrowserAgent(page, brain, goal, task_out, max_steps=task_def["max_steps"])
    result = agent.run()

    page.wait_for_timeout(600)
    video_path = page.video.path()
    context.close()
    browser.close()

    final_video = os.path.join(task_out, f"{task_name}.webm")
    if os.path.exists(video_path):
        shutil.move(video_path, final_video)
    print(f"  recording saved -> {final_video}")
    return result, final_video


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--brain", choices=["scripted", "claude", "local"], default="scripted")
    ap.add_argument("--tasks", default="all", help="comma-separated task names, 'all', or 'custom'")
    ap.add_argument("--headless", action="store_true", default=True)
    ap.add_argument("--headed", dest="headless", action="store_false")
    ap.add_argument("--port", type=int, default=8931)
    ap.add_argument("--model", type=str, help="Ollama model to use for local brain (default: qwen2.5-coder:7b)")
    ap.add_argument("--ollama-url", type=str, help="Ollama server URL (default: http://localhost:11434)")
    args = ap.parse_args()

    # Handle custom task input
    if args.tasks == "custom":
        print("\n" + "="*60)
        print("CUSTOM TASK INPUT")
        print("="*60)
        print("Describe the task you want the agent to complete.")
        print("Example: 'Search for Python tutorials and find the first result'")
        print("="*60)
        custom_task = input("\nEnter your task: ").strip()
        if not custom_task:
            print("Error: Task cannot be empty")
            sys.exit(1)
        task_names = ["custom"]
        task_defs = {
            "custom": {
                "goal": custom_task,
                "start_url": "index.html",
                "max_steps": 15,
                "plan": []  # Custom tasks use brain, not scripted plan
            }
        }
    else:
        task_names = list(TASKS.keys()) if args.tasks == "all" else args.tasks.split(",")
        for t in task_names:
            if t not in TASKS:
                print(f"Unknown task '{t}'. Available: {list(TASKS.keys())}")
                sys.exit(1)
        task_defs = TASKS

    os.makedirs(REC_DIR, exist_ok=True)
    httpd = start_server(args.port)
    base_url = f"http://127.0.0.1:{args.port}"
    time.sleep(0.3)

    print(f"Local demo site running at {base_url}")
    print(f"Brain: {args.brain} | Tasks: {task_names}\n")

    summary = []
    with sync_playwright() as p:
        for name in task_names:
            result, video = run_task(p, name, task_defs[name], args.brain, args.headless, base_url, args.model, args.ollama_url)
            summary.append((name, result, video))

    httpd.shutdown()

    print("\n=== SUMMARY ===")
    for name, result, video in summary:
        print(f"- {name}: {result}\n  video: {video}")


if __name__ == "__main__":
    main()
