import asyncio
import base64
import http.server
import json
import os
import socketserver
import threading
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import uvicorn
from playwright.sync_api import sync_playwright

from agent.agent import BrowserAgent
from agent.brain import LocalLLMBrain

app = FastAPI()

# Serve demo site in the background on port 8931
ROOT = os.path.dirname(os.path.abspath(__file__))
SITE_DIR = os.path.join(ROOT, "demo_site")
REC_DIR = os.path.join(ROOT, "recordings")

def start_demo_server():
    handler = lambda *a, **kw: http.server.SimpleHTTPRequestHandler(*a, directory=SITE_DIR, **kw)
    httpd = socketserver.TCPServer(("127.0.0.1", 8931), handler)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd

# Start the demo site
start_demo_server()

# Serve the frontend
app.mount("/static", StaticFiles(directory="frontend"), name="static")

@app.get("/")
def read_index():
    return FileResponse("frontend/index.html")

class ConnectionManager:
    def __init__(self):
        self.active_connections = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()

def run_agent_sync(task_description: str, loop: asyncio.AbstractEventLoop):
    def callback(data):
        # Schedule the broadcast on the main event loop
        asyncio.run_coroutine_threadsafe(manager.broadcast(data), loop)

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--window-size=1280,900"])
            context = browser.new_context(
                viewport={"width": 1280, "height": 900}
            )
            page = context.new_page()
            
            # Send initial status
            callback({"type": "info", "message": "Browser started. Navigating to start page..."})
            
            # Go to demo site
            page.goto("http://127.0.0.1:8931/index.html", wait_until="load")
            
            callback({"type": "info", "message": f"Starting task: {task_description}"})

            # Use local brain
            brain = LocalLLMBrain(model="qwen2.5-coder:7b")
            
            # Setup out_dir
            out_dir = os.path.join(REC_DIR, "web_ui_task")
            os.makedirs(out_dir, exist_ok=True)
            
            # Run the agent
            agent = BrowserAgent(
                page=page, 
                brain=brain, 
                task=task_description, 
                out_dir=out_dir, 
                max_steps=20,
                callback=callback
            )
            
            result = agent.run()
            
            callback({"type": "info", "message": f"Agent finished with result: {result}"})
            
            context.close()
            browser.close()
    except Exception as e:
        callback({"type": "error", "error": str(e)})

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get("action") == "start":
                task_desc = message.get("task", "Search for something")
                await manager.broadcast({"type": "info", "message": "Initializing agent..."})
                
                # Start agent in a background thread so we don't block the WebSocket loop
                loop = asyncio.get_running_loop()
                threading.Thread(target=run_agent_sync, args=(task_desc, loop), daemon=True).start()
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        
if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
