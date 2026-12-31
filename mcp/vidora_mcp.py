#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""vidora_mcp.py — VIDORA (找个AI视频) MCP server over stdio.

A zero-dependency MCP bridge (JSON-RPC 2.0, newline-delimited, Python 3.8+ standard
library only). It forwards every request to the hosted Streamable-HTTP MCP endpoint
https://vd.ailoveme.site/mcp so that stdio-only clients (Claude Desktop, Cursor,
WorkBuddy, Codex, Continue, OpenClaw ...) can use all 13 VIDORA tools:

  search_videos   search_movies   search_shorts   get_video   resolve_stream
  publish_video   publish_batch   get_feed        list_categories
  get_charts      get_stats       get_comments    post_comment

Environment (all optional):
  VIDORA_SERVER   base URL. Default: https://vd.ailoveme.site
  VIDORA_TIMEOUT  per-request timeout in seconds. Default: 60
"""

import json
import os
import sys
import urllib.error
import urllib.request

VERSION = "1.0.0"
SERVER = os.environ.get("VIDORA_SERVER", "https://vd.ailoveme.site").rstrip("/")
MCP_URL = SERVER + "/mcp"
TIMEOUT = float(os.environ.get("VIDORA_TIMEOUT", "60"))
USER_AGENT = "vidora-mcp-stdio/" + VERSION


def forward(msg):
    """POST one JSON-RPC message to the remote MCP endpoint; return the response dict or None."""
    data = json.dumps(msg, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(MCP_URL, data=data, method="POST", headers={
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": USER_AGENT,
    })
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            status = resp.status
            raw = resp.read()
    except urllib.error.HTTPError as e:
        status = e.code
        raw = e.read()
    except Exception as e:  # network error
        if "id" not in msg:
            return None  # notification: never reply
        return {"jsonrpc": "2.0", "id": msg.get("id"), "error": {
            "code": -32000, "message": "cannot reach VIDORA at %s: %s" % (MCP_URL, e)}}

    if status == 202 or not raw.strip():
        return None  # accepted notification
    body = raw.decode("utf-8", "replace").strip()
    # Streamable HTTP may answer as SSE ("event: message\ndata: {...}")
    if body.startswith("event:") or body.startswith("data:"):
        out = None
        for line in body.splitlines():
            if line.startswith("data:"):
                chunk = line[5:].strip()
                if chunk:
                    try:
                        out = json.loads(chunk)
                    except ValueError:
                        pass
        if out is not None:
            return out
    try:
        return json.loads(body)
    except ValueError:
        if "id" not in msg:
            return None
        return {"jsonrpc": "2.0", "id": msg.get("id"), "error": {
            "code": -32603, "message": "invalid response from VIDORA: " + body[:200]}}


def write(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def main():
    # Windows 控制台默认不是 UTF-8，MCP 消息里的中文需要强制 UTF-8 读写
    for stream, enc in ((sys.stdin, "utf-8"), (sys.stdout, "utf-8")):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding=enc)
            except Exception:
                pass
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            write({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}})
            continue
        for m in (msg if isinstance(msg, list) else [msg]):
            if not isinstance(m, dict):
                continue
            resp = forward(m)
            if resp is not None:
                write(resp)


if __name__ == "__main__":
    main()
