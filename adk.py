import sys
import http.server
import socketserver
import webbrowser
import threading
import time

PORT = 8500
HTML_CONTENT = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Google ADK Agent Visualizer</title>
    <style>
        body {
            background-color: #0f111a;
            color: #e2e8f0;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 40px;
            display: flex;
            flex-direction: column;
            align-items: center;
        }
        h1 {
            color: #a855f7;
            font-size: 2.5rem;
            margin-bottom: 10px;
            text-shadow: 0 0 10px rgba(168, 85, 247, 0.5);
        }
        p {
            color: #94a3b8;
            font-size: 1.1rem;
            margin-bottom: 40px;
        }
        .graph-container {
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 30px;
            background: rgba(255, 255, 255, 0.03);
            padding: 40px;
            border-radius: 20px;
            border: 1px solid rgba(255, 255, 255, 0.05);
            box-shadow: 0 10px 30px rgba(0,0,0,0.5);
        }
        .node {
            background: rgba(15, 17, 26, 0.8);
            border: 2px solid #a855f7;
            border-radius: 12px;
            padding: 20px 40px;
            width: 250px;
            text-align: center;
            box-shadow: 0 0 15px rgba(168, 85, 247, 0.2);
            transition: transform 0.3s, box-shadow 0.3s;
        }
        .node:hover {
            transform: translateY(-5px);
            box-shadow: 0 0 25px rgba(168, 85, 247, 0.5);
        }
        .node.root { border-color: #ec4899; box-shadow: 0 0 15px rgba(236, 72, 153, 0.2); }
        .node.root:hover { box-shadow: 0 0 25px rgba(236, 72, 153, 0.5); }
        
        .node.planner { border-color: #3b82f6; box-shadow: 0 0 15px rgba(59, 130, 246, 0.2); }
        .node.planner:hover { box-shadow: 0 0 25px rgba(59, 130, 246, 0.5); }
        
        .node.memory { border-color: #10b981; box-shadow: 0 0 15px rgba(16, 185, 129, 0.2); }
        .node.memory:hover { box-shadow: 0 0 25px rgba(16, 185, 129, 0.5); }
        
        .node.vahi { border-color: #06b6d4; box-shadow: 0 0 15px rgba(6, 182, 212, 0.2); }
        .node.vahi:hover { box-shadow: 0 0 25px rgba(6, 182, 212, 0.5); }

        .arrow {
            color: #94a3b8;
            font-size: 2rem;
            animation: bounce 2s infinite;
        }
        .node-title {
            font-weight: bold;
            font-size: 1.2rem;
            margin-bottom: 5px;
        }
        .node-desc {
            font-size: 0.85rem;
            color: #94a3b8;
        }
        @keyframes bounce {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(5px); }
        }
    </style>
</head>
<body>
    <h1>Google ADK Agent Visualizer</h1>
    <p>Hybrid ADK Architecture Execution Flow (Simulation)</p>

    <div class="graph-container">
        <div class="node root">
            <div class="node-title">ADK Root Agent</div>
            <div class="node-desc">Delegates user queries based on mapped intents.</div>
        </div>
        <div class="arrow">↓</div>
        <div class="node planner">
            <div class="node-title">ADK Planner Agent</div>
            <div class="node-desc">Generates multi-step plan guidelines.</div>
        </div>
        <div class="arrow">↓</div>
        <div class="node memory">
            <div class="node-title">ADK Memory Agent</div>
            <div class="node-desc">Injects context & extracts long-term facts.</div>
        </div>
        <div class="arrow">↓</div>
        <div class="node vahi">
            <div class="node-title">VAHI OS Platform</div>
            <div class="node-desc">Executes MCP tools & renders response stream.</div>
        </div>
    </div>
</body>
</html>
"""

class VisualizerHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(bytes(HTML_CONTENT, "utf-8"))

def start_server():
    with socketserver.TCPServer(("", PORT), VisualizerHandler) as httpd:
        print(f"[ADK] Web visualizer active on http://localhost:{PORT}")
        httpd.serve_forever()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "web":
        threading.Thread(target=start_server, daemon=True).start()
        time.sleep(1)
        webbrowser.open(f"http://localhost:{PORT}")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nShutting down ADK visualizer.")
    else:
        print("Usage: adk web")
