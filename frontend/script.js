document.addEventListener('DOMContentLoaded', () => {
    const ws = new WebSocket(`ws://${window.location.host}/ws`);
    
    const statusBadge = document.getElementById('status-badge');
    const startBtn = document.getElementById('start-btn');
    const taskInput = document.getElementById('task-input');
    const logsContainer = document.getElementById('logs');
    const browserScreen = document.getElementById('browser-screen');
    const recordingIndicator = document.getElementById('recording-indicator');

    function addLog(content, type = 'info') {
        const div = document.createElement('div');
        div.className = `log-entry ${type}`;
        div.innerHTML = content;
        logsContainer.appendChild(div);
        logsContainer.scrollTop = logsContainer.scrollHeight;
    }

    ws.onopen = () => {
        addLog('Connected to Agent Server.', 'info');
    };

    ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        
        if (data.type === 'info') {
            addLog(data.message, 'info');
        } 
        else if (data.type === 'state') {
            // Update screenshot
            if (data.screenshot) {
                browserScreen.src = `data:image/png;base64,${data.screenshot}`;
            }
            addLog(`[Step ${data.step}] <i>Observing page state...</i>`, 'info');
        }
        else if (data.type === 'action') {
            const actionStr = `<span class="step">[Step ${data.step}]</span> Executed: <b>${data.action_type}</b>`;
            const reasoningStr = `<div class="reasoning">↳ "${data.reasoning}"</div>`;
            addLog(`${actionStr}${reasoningStr}`, 'action');
        }
        else if (data.type === 'error') {
            addLog(`Error: ${data.error}`, 'error');
            resetUI();
        }
        else if (data.type === 'finish') {
            addLog(`<b>Task Complete!</b><br>Result: ${data.result}`, 'finish');
            resetUI();
        }
    };

    ws.onclose = () => {
        addLog('Disconnected from server.', 'error');
        resetUI();
    };

    function resetUI() {
        statusBadge.textContent = 'Ready';
        statusBadge.classList.remove('active');
        recordingIndicator.classList.remove('recording');
        startBtn.disabled = false;
        taskInput.disabled = false;
    }

    startBtn.addEventListener('click', () => {
        const task = taskInput.value.trim();
        if (!task) return;

        // Update UI
        statusBadge.textContent = 'Agent Active';
        statusBadge.classList.add('active');
        recordingIndicator.classList.add('recording');
        startBtn.disabled = true;
        taskInput.disabled = true;
        
        // Clear old logs
        logsContainer.innerHTML = '';
        addLog(`Deploying agent for task: "${task}"`, 'info');
        
        // Reset image
        browserScreen.src = "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='100%' height='100%'><rect width='100%' height='100%' fill='%23121212'/><text x='50%' y='50%' font-family='Inter' font-size='16' fill='%23666' text-anchor='middle' alignment-baseline='middle'>Booting Headless Browser...</text></svg>";

        // Send task to server
        ws.send(JSON.stringify({
            action: 'start',
            task: task
        }));
    });

    taskInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            startBtn.click();
        }
    });
});
