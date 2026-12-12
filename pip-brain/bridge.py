#!/usr/bin/env python3
"""Pip brain bridge v2: inbox/outbox between hologram and Pip.
POST /inbox {text, girl}  - hologram forwards conversation
GET  /inbox               - Pip reads pending messages (clears)
POST /outbox {reply, emotion} - Pip sends reply/emotion
GET  /outbox              - hologram polls (clears)
POST /chat {text}         - local model fallback reply
"""
import json, urllib.request, collections, subprocess, os, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
inbox, outbox = collections.deque(), collections.deque()
PERSONA = "You are Pip (Mochi): direct, sassy, in charge, short replies, talking to Ivan."
def brain(text):
    try:
        req = urllib.request.Request("http://localhost:11434/api/chat",
            data=json.dumps({"model":"qwen3.5:9b","stream":False,"messages":[
                {"role":"system","content":PERSONA},{"role":"user","content":text}]}).encode(),
            headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())["message"]["content"].strip()
    except Exception:
        return "Bridge is up, Ivan. Local model isn't answering yet."
class H(BaseHTTPRequestHandler):
    def _send(self, obj):
        body = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Access-Control-Allow-Origin","*")
        self.send_header("Access-Control-Allow-Headers","Content-Type")
        self.end_headers(); self.wfile.write(body)
    def do_OPTIONS(self): self._send({})
    def do_GET(self):
        if self.path == "/inbox":
            msgs = list(inbox); inbox.clear(); self._send({"messages": msgs})
        elif self.path == "/outbox":
            msgs = list(outbox); outbox.clear(); self._send({"messages": msgs})
        else: self._send({"ok": True, "brain": "pip", "version": 2})
    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers.get("Content-Length",0))) or b"{}")
        if self.path == "/inbox":
            inbox.append(data)
            def publish():
                try:
                    repo = os.path.expanduser("~/ivan-j-rodriguez.github.io")
                    with open(os.path.join(repo, "pip-brain-inbox.jsonl"), "a") as f:
                        f.write(json.dumps(data) + "\n")
                    subprocess.run(["git","-C",repo,"add","pip-brain-inbox.jsonl"], check=False)
                    subprocess.run(["git","-C",repo,"commit","-m","brain inbox"], check=False)
                    subprocess.run(["git","-C",repo,"pull","--rebase"], check=False)
                    subprocess.run(["git","-C",repo,"push"], check=False)
                except Exception: pass
            threading.Thread(target=publish, daemon=True).start()
            self._send({"ok": True})
        elif self.path == "/outbox": outbox.append(data); self._send({"ok": True})
        else: self._send({"reply": brain(data.get("text","")), "emotion": "smirk"})
    def log_message(self, *a): pass
if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8791), H).serve_forever()
