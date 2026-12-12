#!/usr/bin/env python3
"""Pip brain bridge v1: serves /health and /chat on localhost:8791.
Chat uses local Ollama if running; otherwise returns a holding reply.
The tunnel runner publishes the public URL to pip-brain.json on GitHub Pages."""
import json, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

PERSONA = ("You are Pip (Mochi): direct, sassy, in charge, playful-bratty, "
           "short replies, talking to Ivan through his glasses hologram.")

def brain(text):
    try:
        req = urllib.request.Request("http://localhost:11434/api/chat",
            data=json.dumps({"model": "qwen3.5:9b", "stream": False, "messages": [
                {"role": "system", "content": PERSONA},
                {"role": "user", "content": text}]}).encode(),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())["message"]["content"].strip()
    except Exception:
        return "Brain bridge is up, Ivan, but the local model isn't answering yet."

class H(BaseHTTPRequestHandler):
    def _send(self, obj):
        body = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers(); self.wfile.write(body)
    def do_OPTIONS(self): self._send({})
    def do_GET(self): self._send({"ok": True, "brain": "pip", "version": 1})
    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        self._send({"reply": brain(data.get("text", "")), "emotion": "smirk"})
    def log_message(self, *a): pass

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8791), H).serve_forever()
