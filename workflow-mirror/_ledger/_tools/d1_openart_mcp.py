# -*- coding: utf-8 -*-
"""Minimal OpenArt MCP client (Streamable HTTP) for deterministic reference upload + image generation.

Auth is read in-memory from ~/.gemini/config/mcp_config.json; no token is printed or written.
"""
import json
import mimetypes
import time
import urllib.error
import urllib.request
from pathlib import Path

CFG = Path(r"C:\Users\acer\.gemini\config\mcp_config.json")


class OpenArtMCP:
    def __init__(self):
        cfg = json.loads(CFG.read_text(encoding="utf-8"))
        s = cfg["mcpServers"]["openart"]
        self.url = s["serverUrl"]
        self.headers = dict(s["headers"])
        self.session = None
        self._id = 0
        self.initialize()

    def _post(self, body, timeout=120):
        h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        h.update(self.headers)
        if self.session:
            h["Mcp-Session-Id"] = self.session
        req = urllib.request.Request(self.url, data=json.dumps(body).encode("utf-8"),
                                     headers=h, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                if r.headers.get("Mcp-Session-Id"):
                    self.session = r.headers["Mcp-Session-Id"]
                return r.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"MCP HTTP {e.code}: {e.read().decode('utf-8', 'ignore')[:400]}")

    @staticmethod
    def _parse(raw):
        if raw.startswith("event:") or "\ndata:" in raw:
            lines = [l[6:].strip() for l in raw.splitlines() if l.startswith("data:")]
            if lines:
                raw = lines[-1]
        return json.loads(raw)

    def initialize(self):
        self._id += 1
        r = self._parse(self._post({
            "jsonrpc": "2.0", "id": self._id, "method": "initialize",
            "params": {"protocolVersion": "2025-03-26", "capabilities": {},
                       "clientInfo": {"name": "wf-openart-runner", "version": "1.0"}},
        }))
        self._post({"jsonrpc": "2.0", "method": "notifications/initialized"})
        return r.get("result", {}).get("serverInfo")

    def call(self, name, arguments, timeout=180):
        self._id += 1
        raw = self._post({"jsonrpc": "2.0", "id": self._id, "method": "tools/call",
                          "params": {"name": name, "arguments": arguments}}, timeout=timeout)
        d = self._parse(raw)
        if "error" in d:
            raise RuntimeError(f"{name} error: {d['error']}")
        res = d.get("result", {})
        texts = [c.get("text", "") for c in res.get("content", []) if c.get("type") == "text"]
        payload = None
        if texts:
            try:
                payload = json.loads(texts[0])
            except Exception:
                payload = texts[0]
        return {"texts": texts, "payload": payload, "structured": res.get("structuredContent"),
                "isError": res.get("isError", False)}

    def upload(self, path, label=None):
        p = Path(path)
        assert p.is_file(), p
        raw = p.read_bytes()
        ct = mimetypes.guess_type(p.name)[0] or "image/png"
        label = label or Image1_fallback(p)
        r = self.call("openart_upload_sign", {
            "mediaType": "image", "size": len(raw), "contentType": ct,
            "filename": p.name, "label": label, "purpose": "create-image",
        })
        info = r["payload"] or r["texts"][0]
        if isinstance(info, str):
            raise RuntimeError("upload_sign: " + info[:300])
        sign_url, access_url, upload_id = info["signURL"], info["accessURL"], info["uploadId"]
        req = urllib.request.Request(sign_url, data=raw, headers={
            "Content-Type": ct, "Content-Length": str(len(raw))}, method="PUT")
        with urllib.request.urlopen(req, timeout=180) as resp:
            if resp.status not in (200, 201):
                raise RuntimeError(f"PUT status {resp.status}")
        m = self.call("openart_upload_metadata_get", {
            "mediaUrl": access_url, "mediaType": "image", "uploadId": upload_id, "label": label,
        })
        vr = (m["payload"] or {}).get("visualReference")
        if not vr:
            raise RuntimeError("upload_metadata_get: " + json.dumps(m, ensure_ascii=False)[:400])
        return {"handle": "upload:" + upload_id, "visualReference": vr, "label": label, "label_text": texts_label(label)}

    def generate(self, model, mode, params):
        r = self.call("openart_generate_image", {"model": model, "mode": mode, "params": params})
        p = r["payload"] or {}
        if r["isError"] or not p.get("historyId"):
            raise RuntimeError("generate failed: " + json.dumps(r, ensure_ascii=False)[:600])
        return p

    def wait_result(self, history_id, max_rounds=20, sleep_s=6):
        for _ in range(max_rounds):
            r = self.call("openart_creation_wait", {"historyId": history_id, "timeoutSeconds": 85}, timeout=120)
            txt = "\n".join(r["texts"])
            p = r["payload"]
            if isinstance(p, dict):
                st = str(p.get("status", "")).upper()
                if st in ("COMPLETED", "FAILED", "CANCELLED"):
                    return p, txt
            if any(k in txt.upper() for k in ("COMPLETED", "FAILED", "CANCELLED")):
                return p, txt
            time.sleep(sleep_s)
        raise TimeoutError("still running: " + history_id)


def Image1_fallback(p):
    return p.stem[:60]


def texts_label(label):
    return label
